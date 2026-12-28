/*
 * Part of NDLA image-api
 * Copyright (C) 2021 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.imageapi.service

import cats.implicits.*
import com.sksamuel.scrimage.webp.WebpWriter
import com.typesafe.scalalogging.StrictLogging
import no.ndla.common.Clock
import no.ndla.common.aws.NdlaCloudFrontClient
import no.ndla.common.errors.{MissingBucketKeyException, MissingIdException, ValidationException}
import no.ndla.common.implicits.*
import no.ndla.common.model.api.{Deletable, Delete, Missing, UpdateWith}
import no.ndla.common.model.domain.UploadedFile
import no.ndla.common.model.{NDLADate, domain as common}
import no.ndla.database.DBUtility
import no.ndla.imageapi.Props
import no.ndla.imageapi.model.*
import no.ndla.imageapi.model.api.bulk.{
  BulkUploadInput,
  BulkUploadItemDTO,
  BulkUploadItemStatus,
  BulkUploadStateDTO,
  BulkUploadStatus,
}
import no.ndla.imageapi.model.api.{
  ImageMetaInformationV2DTO,
  ImageMetaInformationV3DTO,
  NewImageMetaInformationV2DTO,
  NewOriginalImageFileDTO,
  UpdateImageMetaInformationDTO,
  UpdateOriginalImageFileDTO,
}
import no.ndla.imageapi.model.domain.*
import no.ndla.imageapi.repository.ImageRepository
import no.ndla.imageapi.service.WriteService.{fixedThreadPool, getWebpWriterForFormat}
import no.ndla.imageapi.service.search.{ImageIndexService, TagIndexService}
import no.ndla.language.Language
import no.ndla.language.Language.{mergeLanguageFields, sortByLanguagePriority}
import no.ndla.language.model.LanguageField
import no.ndla.network.tapir.auth.TokenUser
import scalikejdbc.DBSession

import java.nio.file.{Files, Path}
import java.util.UUID
import java.util.concurrent.atomic.AtomicReference
import java.util.concurrent.{
  ExecutorService,
  Executors,
  LinkedBlockingQueue,
  ThreadPoolExecutor,
  TimeUnit,
  TimeoutException,
}
import scala.concurrent.duration.{Duration, DurationInt}
import scala.concurrent.{Await, ExecutionContext, Future}
import scala.util.Using.Releasable
import scala.util.{Failure, Success, Try, Using}

class WriteService(using
    converterService: ConverterService,
    validationService: ValidationService,
    imageRepository: ImageRepository,
    imageIndexService: ImageIndexService,
    imageStorage: ImageStorageService,
    imageConverter: ImageConverter,
    tagIndexService: TagIndexService,
    cloudFrontClient: NdlaCloudFrontClient,
    dbUtility: DBUtility,
    clock: Clock,
    random: Random,
    props: Props,
    bulkUploadStore: BulkUploadStore,
) extends StrictLogging {

  /** Shared pool for variant generation + upload. Variant work mixes CPU (resize/webp encode) with IO (S3 upload), so
    * we size it to ~2× cores to keep cores busy while some tasks block on IO. Used by all callers of
    * [[uploadImageWithVariants]] so total system-wide variant threads are bounded regardless of request concurrency.
    */
  private val variantExecutor: ExecutorService = fixedThreadPool(math.max(4, sys.runtime.availableProcessors() * 2))
  private val variantEc: ExecutionContext      =
    ExecutionContext.fromExecutor(variantExecutor, ex => logger.error("Variant worker failed", ex))

  private val bulkItemParallelism: Int          = 4
  private val bulkItemExecutor: ExecutorService = fixedThreadPool(bulkItemParallelism)

  def deleteImageLanguageVersionV2(
      imageId: Long,
      language: String,
      user: TokenUser,
  ): Try[Option[ImageMetaInformationV2DTO]] = {
    deleteImageLanguageVersion(imageId, language, user).flatMap {
      case Some(updated) =>
        converterService.asApiImageMetaInformationWithDomainUrlV2(updated, None, user.some).map(_.some)
      case None => Success(None)
    }
  }

  def deleteImageLanguageVersionV3(
      imageId: Long,
      language: String,
      user: TokenUser,
  ): Try[Option[ImageMetaInformationV3DTO]] = {
    deleteImageLanguageVersion(imageId, language, user).flatMap {
      case Some(updated) => converterService.asApiImageMetaInformationV3(updated, None, user.some).map(_.some)
      case None          => Success(None)
    }
  }

  private def deleteFileForLanguageIfUnused(imageId: Long, images: Seq[ImageFileData], language: String): Try[Unit] = {
    val imageFileToDelete = images.find(_.language == language)
    val otherLangs        = images.filterNot(_.language == language)
    imageFileToDelete match {
      case Some(fileToDelete) if !otherLangs.exists(_.fileName == fileToDelete.fileName) =>
        deleteImageAndVariants(fileToDelete)
      case Some(_) =>
        logger.info("Image is used by other languages. Skipping file delete")
        Success(())
      case None =>
        logger.warn(
          s"Deleting language for image without imagefile. This is weird. [imageId = $imageId, language = $language]"
        )
        Success(())
    }
  }

  private[service] def deleteImageLanguageVersion(
      imageId: Long,
      language: String,
      user: TokenUser,
  ): Try[Option[ImageMetaInformation]] = permitTry {
    imageRepository.withId(imageId).? match {
      case Some(existing) if converterService.getSupportedLanguages(existing).contains(language) =>
        val newImage = converterService.withoutLanguage(existing, language, user)

        // If last language version delete entire image
        val isLastLanguage = converterService.getSupportedLanguages(newImage).isEmpty
        if (isLastLanguage) {
          deleteImageAndFiles(imageId).map(_ => None)
        } else {
          deleteFileForLanguageIfUnused(imageId, existing.images, language).??
          updateAndIndexImage(imageId, newImage, existing.some).map(_.some)
        }

      case Some(_) => Failure(ImageNotFoundException(s"Image with id $imageId does not exist in language '$language'."))
      case None    => Failure(ImageNotFoundException(s"Image with id $imageId was not found, and could not be deleted."))
    }
  }

  def deleteImageAndFiles(imageId: Long): Try[Long] = for {
    maybeImageToDelete <- imageRepository.withId(imageId)
    toDelete           <- maybeImageToDelete.toTry(
      ImageNotFoundException(s"Image with id $imageId was not found, and could not be deleted.")
    )
    metaDeleted          <- imageRepository.delete(imageId)
    filesDeleted         <- toDelete.images.traverse(image => deleteImageAndVariants(image))
    originalFilesDeleted <- deleteOriginalFiles(toDelete.originalFiles)
    indexDeleted         <- imageIndexService.deleteDocument(imageId).flatMap(tagIndexService.deleteDocument)
  } yield indexDeleted

  def copyImage(imageId: Long, newFile: UploadedFile, user: TokenUser): Try[ImageMetaInformation] = {
    imageRepository.withId(imageId) match {
      case Success(Some(existing)) =>
        val now       = clock.now()
        val newTitles = existing.titles.map(t => t.copy(title = t.title + " (Kopi)"))
        val toInsert  = existing.copy(
          id = None,
          titles = newTitles,
          images = Seq.empty,
          editorNotes = Seq(EditorNote(now, user.id, s"Image created as a copy of image with id '$imageId'.")),
          originalFiles = Seq.empty,
        )

        insertAndStoreImage(
          toInsert,
          newFile,
          existing.some,
          converterService.getSupportedLanguages(existing),
          Seq.empty,
          user,
        )
      case Success(None) => Failure(new ImageNotFoundException(s"Image with id $imageId was not found."))
      case Failure(ex)   => Failure(ex)
    }
  }

  private def insertAndStoreImage(
      toInsert: ImageMetaInformation,
      file: UploadedFile,
      copiedFrom: Option[ImageMetaInformation],
      languages: Seq[String],
      newOriginalFiles: Seq[NewOriginalImageFile],
      user: TokenUser,
  ): Try[ImageMetaInformation] = permitTry {
    (
      validationService.validateImageFile(file) match {
        case Some(validationMessage) => Failure(new ValidationException(errors = Seq(validationMessage)))
        case _                       => Success(())
      }
    ).?
    validateNewOriginalFiles(newOriginalFiles).??

    validationService.validate(toInsert, copiedFrom).??

    val fileLanguages =
      if (languages.isEmpty) Seq(Language.DefaultLanguage)
      else languages
    val uploadedImage = uploadImageWithVariants(file).?
    val imageFiles    = fileLanguages.map(converterService.toImageFileData(uploadedImage, _))
    val originalFiles = uploadOriginalFiles(newOriginalFiles, user)
      .recoverWith { ex =>
        deleteImageAndVariants(imageFiles.head)
          .failed
          .foreach(logger.error("Failed to clean up image after failed upload", _))
        Failure(ex)
      }
      .?

    val deleteUploadedImages = (reason: Throwable) => {
      logger.info(s"Deleting images because of: ${reason.getMessage}", reason)
      deleteImageAndVariants(imageFiles.head) match {
        case Success(_)  => ()
        case Failure(ex) => logger.error("Failed to clean up image after failed indexing", ex)
      }
      deleteOriginalFiles(originalFiles).failed.foreach(logger.error("Failed to clean up original files", _))
    }

    val toInsertWithImageFile =
      withOriginalFiles(toInsert, Seq.empty, Seq.empty, originalFiles, user).copy(images = imageFiles)
    val insertedMeta = imageRepository
      .insert(toInsertWithImageFile)
      .recoverWith { ex =>
        deleteUploadedImages(ex)
        Failure(ex)
      }
      .?
    val imageId = insertedMeta.id.toTry(MissingIdException("Could not find id of stored metadata. This is a bug.")).?

    imageIndexService
      .indexDocument(insertedMeta)
      .recoverWith { e =>
        deleteUploadedImages(e)
        imageRepository.delete(imageId): Unit
        Failure(e)
      }
      .??

    tagIndexService.indexDocument(insertedMeta) match {
      case Success(_) => Success(insertedMeta)
      case Failure(e) =>
        deleteUploadedImages(e)
        imageIndexService.deleteDocument(imageId): Unit
        tagIndexService.deleteDocument(imageId): Unit
        imageRepository.delete(imageId): Unit
        Failure(e)
    }
  }

  def storeNewImage(
      newImage: NewImageMetaInformationV2DTO,
      file: UploadedFile,
      originalFiles: Seq[UploadedFile],
      user: TokenUser,
  ): Try[ImageMetaInformation] = {
    val toInsert = converterService.asDomainImageMetaInformationV2(newImage, user)
    withNotes(originalFiles, newImage.originalFiles).flatMap { newOriginalFiles =>
      insertAndStoreImage(toInsert, file, None, Seq(newImage.language), newOriginalFiles, user)
    }
  }

  private val bulkUploadExecutor: ExecutorService = fixedThreadPool(1)

  /** Starts a bulk image upload session. Initializes Redis state under `uploadId`, schedules the upload work on a
    * background worker, and returns immediately. Progress (and the eventual result or failure) is tracked through the
    * Redis state.
    *
    * The worker processes items concurrently with bounded parallelism. If any item fails the entire batch is rolled
    * back: previously stored images are deleted and the upload state is marked as Failed. Once a failure is observed,
    * items not yet picked up are skipped; in-flight items finish and are included in the rollback. On success the state
    * is marked Complete with each stored image attached to its corresponding item.
    *
    * `stagingDir` and the files inside it are deleted by the worker once processing is finished, regardless of outcome.
    */
  def batchStoreImages(uploadId: UUID, items: List[BulkUploadInput], stagingDir: Path, user: TokenUser): Try[Unit] = {
    val initialItems = items.map { item =>
      BulkUploadItemDTO(
        fileName = item.file.fileName,
        status = BulkUploadItemStatus.Pending,
        image = None,
        error = None,
      )
    }
    val initialState = BulkUploadStateDTO(
      status = BulkUploadStatus.Pending,
      total = items.size,
      completed = 0,
      failed = 0,
      items = initialItems,
      error = None,
    )
    implicit val ec: ExecutionContext = ExecutionContext.fromExecutor(
      bulkUploadExecutor,
      ex => logger.error(s"Bulk upload $uploadId: failed to process item", ex),
    )

    bulkUploadStore
      .set(uploadId, initialState)
      .map { _ =>
        logger.info(s"Bulk upload $uploadId: queued ${items.size} item(s) for processing")
        Future(runBulkUpload(uploadId, items, stagingDir, user, initialState)): Unit
      }
  }

  private[service] def runBulkUpload(
      uploadId: UUID,
      items: List[BulkUploadInput],
      stagingDir: Path,
      user: TokenUser,
      initialState: BulkUploadStateDTO,
  ): Unit = {
    val total     = items.size
    val startedAt = System.currentTimeMillis()
    val running   = initialState.copy(status = BulkUploadStatus.Running)
    persistState(uploadId, running)
    logger.info(s"Bulk upload $uploadId: starting processing of $total item(s) with parallelism $bulkItemParallelism")

    val progressRef                = new AtomicReference(BulkUploadProgress(running))
    given itemEc: ExecutionContext = ExecutionContext.fromExecutor(
      bulkItemExecutor,
      ex => logger.error(s"Bulk upload $uploadId: item worker failed", ex),
    )

    val itemFutures = items
      .zipWithIndex
      .map { case (item, idx) =>
        Future {
          if (!progressRef.get.toOption.exists(_.hasFailed)) {
            processBulkItem(uploadId, total, idx, item, user, progressRef)
          }
        }
      }
    Try(Await.result(Future.sequence(itemFutures), Duration.Inf)): Unit

    val elapsedMs = System.currentTimeMillis() - startedAt
    progressRef
      .get
      .toOption
      .foreach { progress =>
        val finalState = progress.failure match {
          case None =>
            logger.info(s"Bulk upload $uploadId: complete — $total item(s) stored in ${elapsedMs}ms")
            progress.state.asComplete
          case Some(ex) =>
            logger.error(
              s"Bulk upload $uploadId: failed after ${elapsedMs}ms; rolling back ${progress.stored.size} previously stored image(s)"
            )
            rollbackStoredImages(uploadId, progress.stored)
            logger.error(s"Bulk upload $uploadId: marked as failed", ex)
            progress.state.asFailed(ex)
        }
        persistState(uploadId, finalState)
      }
    cleanupStagingDir(stagingDir)
  }

  private def processBulkItem(
      uploadId: UUID,
      total: Int,
      itemIdx: Int,
      item: BulkUploadInput,
      user: TokenUser,
      progressRef: AtomicReference[BulkUploadProgress],
  ): Unit = {
    val whichImg = s"${itemIdx + 1}/$total"
    val fileName = item.file.fileName.getOrElse("<unknown>")

    transitionAndPersist(uploadId, progressRef, p => p.copy(state = p.state.setUploading(itemIdx)))
    logger.info(s"Bulk upload $uploadId: uploading item $whichImg (fileName = $fileName)")

    val result = for {
      stored <- storeNewImage(item.metadata, item.file, Seq.empty, user)
      dto    <- converterService.asApiImageMetaInformationV3(stored, None, Some(user))
    } yield stored -> dto

    result match {
      case Success((domainImg, dto)) =>
        logger.info(s"Bulk upload $uploadId: completed item $whichImg")
        transitionAndPersist(
          uploadId,
          progressRef,
          p => p.copy(state = p.state.setDone(itemIdx, dto), stored = domainImg :: p.stored),
        )
      case Failure(ex) =>
        logger.error(s"Bulk upload $uploadId: failed on item $whichImg", ex)
        transitionAndPersist(
          uploadId,
          progressRef,
          p => p.copy(state = p.state.setFailed(itemIdx, ex), failure = p.failure.orElse(Some(ex))),
        )
    }
  }

  private case class BulkUploadProgress(
      state: BulkUploadStateDTO,
      stored: List[ImageMetaInformation] = Nil,
      failure: Option[Throwable] = None,
  ) {
    def hasFailed: Boolean = failure.isDefined
  }

  // Serializes state transitions with their Redis write so SSE consumers never see an older snapshot
  // arrive after a newer one. Holds the lock only across the in-memory update + Redis set; the
  // actual upload work happens outside.
  private def transitionAndPersist(
      uploadId: UUID,
      progressRef: AtomicReference[BulkUploadProgress],
      f: BulkUploadProgress => BulkUploadProgress,
  ): Unit = progressRef.synchronized {
    progressRef
      .get
      .toOption
      .map(f)
      .foreach { updated =>
        progressRef.set(updated)
        persistState(uploadId, updated.state)
      }
  }

  private def persistState(uploadId: UUID, state: BulkUploadStateDTO): Unit =
    bulkUploadStore.set(uploadId, state) match {
      case Success(_)  => ()
      case Failure(ex) => logger.error(s"Bulk upload $uploadId: failed to persist state to redis", ex)
    }

  private def rollbackStoredImages(uploadId: UUID, stored: List[ImageMetaInformation]): Unit = stored.foreach { img =>
    img
      .id
      .foreach { id =>
        deleteImageAndFiles(id) match {
          case Success(_)  => ()
          case Failure(ex) => logger.error(s"Bulk upload $uploadId: failed to roll back image $id", ex)
        }
      }
  }

  private def cleanupStagingDir(stagingDir: Path): Unit = {
    Try {
      if (Files.exists(stagingDir)) {
        Using(Files.walk(stagingDir).nn) { dirStream =>
          dirStream.sorted(java.util.Comparator.reverseOrder()).nn.forEach(Files.deleteIfExists(_): Unit)
        }: Unit
      }
    }.recover { ex =>
      logger.warn(s"Failed to clean up bulk upload staging dir $stagingDir", ex)
    }: Unit
  }

  private def hasChangedMetadata(lhs: ImageMetaInformation, rhs: ImageMetaInformation): Boolean = {
    val withoutMetas = (i: ImageMetaInformation) => i.copy(images = Seq.empty, updated = NDLADate.MIN, updatedBy = "")

    withoutMetas(lhs) != withoutMetas(rhs)
  }

  def mergeDeletableLanguageFields[A <: LanguageField[?]](
      existing: Seq[A],
      updated: Deletable[A],
      language: String,
  ): Seq[A] = (
    updated match {
      case Left(_)               => existing.filterNot(_.language == language)
      case Right(None)           => existing
      case Right(Some(newValue)) => existing.filterNot(_.language == language) :+ newValue
    }
  ).filterNot(_.isEmpty)

  private[service] def mergeImageMeta(
      existing: ImageMetaInformation,
      toMerge: UpdateImageMetaInformationDTO,
      user: TokenUser,
  ): Try[ImageMetaInformation] = {
    val now    = clock.now()
    val userId = user.id

    val alttexts = toMerge.alttext match {
      case Missing           => existing.alttexts
      case Delete            => existing.alttexts.filterNot(_.language == toMerge.language)
      case UpdateWith(value) => existing.alttexts.filterNot(_.language == toMerge.language) :+
          converterService.asDomainAltText(value, toMerge.language)
    }

    val newImageMeta = existing.copy(
      titles = mergeLanguageFields(
        existing.titles,
        toMerge.title.toSeq.map(t => converterService.asDomainTitle(t, toMerge.language)),
      ),
      alttexts = alttexts,
      copyright = toMerge.copyright.map(c => converterService.toDomainCopyright(c)).getOrElse(existing.copyright),
      tags = mergeTags(existing.tags, toMerge.tags.toSeq.map(t => converterService.toDomainTag(t, toMerge.language))),
      captions = mergeLanguageFields(
        existing.captions,
        toMerge.caption.toSeq.map(c => converterService.toDomainCaption(c, toMerge.language)),
      ),
      updated = now,
      updatedBy = userId,
      modelReleased = toMerge.modelReleased.getOrElse(existing.modelReleased),
      inactive = toMerge.inactive.getOrElse(existing.inactive),
      aiGenerated = toMerge.aiGenerated.orElse(existing.aiGenerated),
    )

    val existingLanguages = converterService.getSupportedLanguages(existing)
    val isNewLanguage     = !existingLanguages.contains(toMerge.language)
    val newEditorNotes    = {
      if (isNewLanguage) existing.editorNotes :+ EditorNote(now, userId, s"Added new language '${toMerge.language}'.")
      else if (hasChangedMetadata(existing, newImageMeta)) existing.editorNotes :+
        EditorNote(now, userId, "Updated image data.")
      else existing.editorNotes
    }

    insertImageCopyIfNoImage(existing.images, toMerge.language).map(newImages =>
      newImageMeta.copy(images = newImages, editorNotes = newEditorNotes)
    )
  }

  private def insertImageCopyIfNoImage(
      images: Seq[domain.ImageFileData],
      language: String,
  ): Try[Seq[domain.ImageFileData]] = {
    if (images.exists(_.language == language)) {
      Success(images)
    } else {
      sortByLanguagePriority(images).headOption match {
        case Some(imageToCopy) => Success(images :+ imageToCopy.copy(language = language))
        case None              => Failure(ImageCopyException("Could not find any imagefilemeta when attempting copy."))
      }
    }
  }

  private def mergeTags(existing: Seq[common.Tag], updated: Seq[common.Tag]): Seq[common.Tag] = {
    val toKeep = existing.filterNot(item => updated.map(_.language).contains(item.language))
    (toKeep ++ updated).filterNot(_.tags.isEmpty)
  }

  private def updateAndIndexImage(
      imageId: Long,
      image: ImageMetaInformation,
      oldImage: Option[ImageMetaInformation],
  ): Try[ImageMetaInformation] = {
    for {
      validated     <- validationService.validate(image, oldImage)
      updated       <- imageRepository.update(validated, imageId)
      indexed       <- imageIndexService.indexDocument(updated)
      indexedByTags <- tagIndexService.indexDocument(indexed)
    } yield indexedByTags
  }

  private def updateImageFile(
      newFile: UploadedFile,
      oldImage: ImageMetaInformation,
      language: String,
      user: TokenUser,
  ): Try[ImageMetaInformation] = permitTry {
    val uploaded            = uploadImageWithVariants(newFile).?
    val imageFileFromUpload = converterService.toImageFileData(uploaded, language)

    val imageForLang  = oldImage.images.find(_.language == language)
    val allOtherPaths = oldImage.images.filterNot(_.language == language).map(_.fileName)
    val newImageFile  = imageForLang match {
      case Some(existingImage) if !allOtherPaths.contains(existingImage.fileName) =>
        // Put new image file at old path if no other languages use it
        val movedImage = moveImageAndVariants(imageFileFromUpload, existingImage.fileName).?
        movedImage
      case _ => imageFileFromUpload
    }
    props
      .CloudFrontDistributionId
      .foreach(distId => {
        cloudFrontClient
          .createInvalidation(distId, Seq(s"/${newImageFile.fileName}", s"/${newImageFile.fileName}/*"))
          .recover { case ex =>
            logger.error(s"Failed to create CloudFront invalidation for image '${newImageFile.fileName}'", ex)
          }
      }): Unit
    val withNew = converterService.withNewImageFile(oldImage, newImageFile, language, user)
    Success(withNew)
  }

  private[service] def updateImageAndFile(
      imageId: Long,
      updateMeta: UpdateImageMetaInformationDTO,
      newFile: Option[UploadedFile],
      newOriginalFileUploads: Seq[UploadedFile],
      user: TokenUser,
  ): Try[ImageMetaInformation] = {
    imageRepository.withId(imageId) match {
      case Success(Some(oldImage)) => permitTry {
          val newOriginalFiles = withNotes(newOriginalFileUploads, updateMeta.newOriginalFiles).?
          validateNewOriginalFiles(newOriginalFiles).??
          val keptOriginalFiles     = keepOriginalFiles(oldImage.originalFiles, updateMeta.originalFiles).?
          val uploadedOriginalFiles = uploadOriginalFiles(newOriginalFiles, user).?

          val updated = for {
            overwritten <- newFile match {
              case Some(file) => validationService.validateImageFile(file) match {
                  case Some(validationMessage) => Failure(new ValidationException(errors = Seq(validationMessage)))
                  case _                       => updateImageFile(file, oldImage, updateMeta.language, user)
                }
              case _ => Success(oldImage)
            }
            merged  <- mergeImageMeta(overwritten, updateMeta, user)
            newImage = withOriginalFiles(merged, oldImage.originalFiles, keptOriginalFiles, uploadedOriginalFiles, user)
            indexed <- updateAndIndexImage(imageId, newImage, oldImage.some)
          } yield indexed

          updated match {
            case Success(indexed) =>
              val removed = oldImage.originalFiles.filterNot(file => keptOriginalFiles.exists(_.id == file.id))
              deleteOriginalFiles(removed).failed.foreach(logger.error("Failed to delete removed original files", _))
              Success(indexed)
            case Failure(ex) =>
              deleteOriginalFiles(uploadedOriginalFiles)
                .failed
                .foreach(logger.error("Failed to clean up original files after failed update", _))
              Failure(ex)
          }
        }
      case Success(None) => Failure(new ImageNotFoundException(s"Image with id $imageId found"))
      case Failure(ex)   => Failure(ex)
    }
  }

  def updateImage(
      imageId: Long,
      updateMeta: UpdateImageMetaInformationDTO,
      newFile: Option[UploadedFile],
      user: TokenUser,
  ): Try[ImageMetaInformationV2DTO] = for {
    updated   <- updateImageAndFile(imageId, updateMeta, newFile, Seq.empty, user)
    converted <- converterService.asApiImageMetaInformationWithDomainUrlV2(updated, updateMeta.language.some, user.some)
  } yield converted

  def updateImageV3(
      imageId: Long,
      updateMeta: UpdateImageMetaInformationDTO,
      newFile: Option[UploadedFile],
      newOriginalFiles: Seq[UploadedFile],
      user: TokenUser,
  ): Try[ImageMetaInformationV3DTO] = for {
    updated   <- updateImageAndFile(imageId, updateMeta, newFile, newOriginalFiles, user)
    converted <- converterService.asApiImageMetaInformationV3(updated, updateMeta.language.some, user.some)
  } yield converted

  private[service] def getFileExtension(fileName: String): Option[String] = {
    fileName.lastIndexOf(".") match {
      case index: Int if index > -1 => Some(fileName.drop(index))
      case _                        => None
    }
  }

  private def uniqueBucketKey(prefix: String, file: UploadedFile): String = {
    val extension = file.fileName.flatMap(getFileExtension).getOrElse("")
    LazyList.continually(s"$prefix${random.string(12)}$extension").dropWhile(imageStorage.objectExists).head
  }

  private[service] def uploadImageWithVariants(file: UploadedFile): Try[UploadedImage] = {
    val fileName = uniqueBucketKey("", file)

    val processableStream = imageConverter.uploadedFileToImageStream(file, fileName) match {
      case Success(stream: ImageStream.Processable)   => stream
      case Success(stream: ImageStream.Gif)           => return uploadGifImageStream(stream)
      case Success(stream: ImageStream.Unprocessable) => return uploadImageStream(stream, None, None)
      case Failure(ex)                                => return Failure(ex)
    }

    val processableImage = ProcessableImage.fromStream(processableStream) match {
      case Success(image) => image
      case Failure(ex)    => return Failure(ex)
    }
    val dimensions = ImageDimensions(processableImage.image.width, processableImage.image.height)
    val exifData   = processableImage.image.getMetadata.toOption.flatMap(ExifUtil.extractMetadataMap)

    // Since a stream cannot be read from twice, we need to create a new stream for uploading the original image.
    // At this point we know that the image is processable, so we can safely create a new processable ImageStream.
    val originalImageStream =
      ImageStream.Processable(file.createStream(), fileName, file.fileSize, processableStream.format)

    val variantsFuture =
      generateAndUploadVariantsAsync(processableImage, dimensions, fileName, processableImage.format)(using variantEc)
    val maybeUploadedOriginalImage =
      uploadImageStream(originalImageStream, Some(dimensions), ExifUtil.extractDate(exifData))
    val maybeVariants = Try(Await.result(variantsFuture, 1.minute))

    maybeVariants match {
      case Failure(_: TimeoutException) => variantsFuture.onComplete {
          case Success(variants) if variants.nonEmpty =>
            logger.warn(
              s"Variant generation for $fileName completed after timeout; deleting ${variants.size} orphan variant(s)"
            )
            imageStorage.deleteObjects(variants.map(_.bucketKey)): Unit
          case _ => ()
        }(using variantEc)
      case _ => ()
    }

    (maybeUploadedOriginalImage, maybeVariants) match {
      case (Success(uploadedImage), Success(variants)) => Success(uploadedImage.copy(variants = variants))
      case (Failure(ex), variants)                     =>
        variants.foreach(v => imageStorage.deleteObjects(v.map(_.bucketKey)))
        Failure(ex)
      case (original, Failure(ex)) =>
        original.foreach(i => imageStorage.deleteObject(i.fileName))
        Failure(ex)
    }
  }

  /** Generate and upload image variants for `image` asynchronously. If any exceptions occur during generation/uploading
    * of the variants, they will be returned in a `Future.failed`.
    */
  private[service] def generateAndUploadVariantsAsync(
      image: ProcessableImage,
      dimensions: ImageDimensions,
      fileName: String,
      format: ProcessableImageFormat,
  )(using ExecutionContext): Future[Seq[ImageVariant]] = {
    val variantSizes = ImageVariantSize.forDimensions(dimensions)
    if (variantSizes.size <= 0) {
      return Future.successful(Seq.empty)
    }

    variantSizes
      .traverse { variantSize =>
        Future {
          for {
            resizedImage <- imageConverter.resizeToVariantSize(image, variantSize)
            webpWriter   <- getWebpWriterForFormat(format)
            webpStream   <- resizedImage.toProcessableStreamWithWriter(webpWriter, ProcessableImageFormat.Webp)
            bucketKey     = ImageVariant.bucketKeyFor(fileName, variantSize)
            imageVariant <- imageStorage
              .uploadFromStream(bucketKey, webpStream.stream, webpStream.contentLength, ImageContentType.Webp)
              .map(_ => ImageVariant(variantSize, bucketKey))
          } yield imageVariant
        }
      }
      .flatMap { results =>
        val (failures, successes) = results.partitionMap(_.toEither)
        failures match {
          case Seq()            => Future.successful(successes)
          case uploadExceptions =>
            val deleteResult = imageStorage.deleteObjects(successes.map(_.bucketKey))
            val exs          = uploadExceptions ++ deleteResult.failed.toOption
            Future.failed(ImageVariantsUploadException("Failed to upload image variant(s)", exs))
        }
      }
  }

  private def uploadGifImageStream(gifImageStream: ImageStream.Gif): Try[UploadedImage] = ScrimageUtil
    .getDimensionsFromGifStream(gifImageStream)
    .flatMap((stream, dim) => uploadImageStream(stream, dim.some, None))

  private def uploadImageStream(
      stream: ImageStream,
      dimensions: Option[ImageDimensions],
      originalDate: Option[String],
  ): Try[UploadedImage] = Using(stream) { imageStream =>
    val contentLength = imageStream.contentLength
    val contentType   = imageStream.contentType
    imageStorage
      .uploadFromStream(imageStream.fileName, imageStream.stream, contentLength, contentType)
      .map(bucketKey =>
        UploadedImage(
          fileName = bucketKey,
          size = contentLength,
          contentType = contentType,
          dimensions = dimensions,
          variants = Seq.empty,
          originalDate = originalDate,
        )
      )
  }.flatten

  private[service] def withNotes(
      files: Seq[UploadedFile],
      notes: Option[Seq[NewOriginalImageFileDTO]],
  ): Try[Seq[NewOriginalImageFile]] = notes match {
    case None                                    => Success(files.map(NewOriginalImageFile(_, None)))
    case Some(notes) if notes.size == files.size =>
      Success(files.zip(notes).map((file, dto) => NewOriginalImageFile(file, normalizeNote(dto.note))))
    case Some(notes) => Failure(
        ValidationException(
          "originalFiles",
          s"Got notes for ${notes.size} original file(s), but ${files.size} original file(s) were uploaded.",
        )
      )
  }

  private def normalizeNote(note: Option[String]): Option[String] = note.map(_.trim.nn).filter(_.nonEmpty)

  private def validateNewOriginalFiles(files: Seq[NewOriginalImageFile]): Try[Unit] =
    files.flatMap(file => validationService.validateNewOriginalFile(file.file, file.note)) match {
      case Seq()  => Success(())
      case errors => Failure(new ValidationException(errors = errors))
    }

  private[service] def keepOriginalFiles(
      existing: Seq[OriginalImageFile],
      toKeep: Option[Seq[UpdateOriginalImageFileDTO]],
  ): Try[Seq[OriginalImageFile]] = toKeep match {
    case None       => Success(existing)
    case Some(keep) => keep.filterNot(dto => existing.exists(_.id == dto.id)) match {
        case Seq() => Success(
            existing.flatMap(file => keep.find(_.id == file.id).map(dto => file.copy(note = normalizeNote(dto.note))))
          )
        case unknown => Failure(
            ValidationException("originalFiles", s"Unknown original file id(s): ${unknown.map(_.id).mkString(", ")}")
          )
      }
  }

  private def withOriginalFiles(
      image: ImageMetaInformation,
      existing: Seq[OriginalImageFile],
      kept: Seq[OriginalImageFile],
      added: Seq[OriginalImageFile],
      user: TokenUser,
  ): ImageMetaInformation = {
    val now          = clock.now()
    val removedNotes = existing
      .filterNot(file => kept.exists(_.id == file.id))
      .map(file => EditorNote(now, user.id, s"Removed original file '${file.fileName}'."))
    val changedNotes = kept
      .filter(file => existing.exists(old => old.id == file.id && old.note != file.note))
      .map(file => EditorNote(now, user.id, s"Updated note on original file '${file.fileName}'."))
    val addedNotes = added.map(file => EditorNote(now, user.id, s"Added original file '${file.fileName}'."))

    image.copy(
      originalFiles = kept ++ added,
      editorNotes = image.editorNotes ++ removedNotes ++ changedNotes ++ addedNotes,
    )
  }

  private def uploadOriginalFiles(files: Seq[NewOriginalImageFile], user: TokenUser): Try[Seq[OriginalImageFile]] = {
    val now                 = clock.now()
    val results             = LazyList.from(files).map(uploadOriginalFile(_, user, now))
    val (successes, failed) = results.span(_.isSuccess)
    val uploaded            = successes.flatMap(_.toOption)
    failed.headOption match {
      case Some(Failure(ex)) =>
        deleteOriginalFiles(uploaded).failed.foreach(logger.error("Failed to clean up original files", _))
        Failure(ex)
      case _ => Success(uploaded)
    }
  }

  private def uploadOriginalFile(
      newFile: NewOriginalImageFile,
      user: TokenUser,
      now: NDLADate,
  ): Try[OriginalImageFile] = permitTry {
    val file        = newFile.file
    val fileName    = file.fileName.getOrElse("")
    val contentType = file
      .contentType
      .flatMap(ImageContentType.withNameOption)
      .toTry(ValidationException("originalFiles", s"The file $fileName has an invalid content type."))
      .?
    val bucketKey  = uniqueBucketKey(OriginalImageFile.BucketPrefix, file)
    val dimensions = readDimensions(file)
    Using(file.createStream())(imageStorage.uploadFromStream(bucketKey, _, file.fileSize, contentType)).flatten.??

    Success(
      OriginalImageFile(
        id = UUID.randomUUID().nn,
        bucketKey = bucketKey,
        fileName = fileName,
        size = file.fileSize,
        contentType = contentType,
        dimensions = dimensions,
        note = newFile.note,
        uploadedBy = user.id,
        uploaded = now,
      )
    )
  }

  private def readDimensions(file: UploadedFile): Option[ImageDimensions] =
    imageConverter.uploadedFileToImageStream(file, file.fileName.getOrElse("")) match {
      case Success(stream: ImageStream.Processable) => ProcessableImage
          .fromStream(stream)
          .toOption
          .map(image => ImageDimensions(image.image.width, image.image.height))
      case Success(stream: ImageStream.Gif)           => ScrimageUtil.getDimensionsFromGifStream(stream).toOption.map(_._2)
      case Success(stream: ImageStream.Unprocessable) =>
        stream.stream.close()
        None
      case Failure(_) => None
    }

  private def deleteOriginalFiles(files: Seq[OriginalImageFile]): Try[Unit] =
    if (files.isEmpty) Success(())
    else imageStorage.deleteObjects(files.map(_.bucketKey))

  private def deleteImageAndVariants(image: ImageFileData): Try[Unit] = {
    val variantsResult = imageStorage.deleteObjects(image.variants.map(_.bucketKey))
    val imageResult    = imageStorage.deleteObject(image.fileName)

    variantsResult.failed.toOption ++ imageResult.failed.toOption match {
      case Nil => Success(())
      case exs => Failure(ImageDeleteException("Failed to delete original image and/or variants", exs.toSeq))
    }
  }

  /** Batch job that fetches all images from S3, extracts EXIF data, and updates the database. Images that already have
    * non-empty exifData are skipped. Missing S3 objects are ignored.
    */
  def extractAndStoreExifDataForExistingImages(): Try[Unit] = {
    val batchSize     = 20
    val batchIterator = imageRepository.getImageMetaBatched(batchSize) match {
      case Success(it) => it
      case Failure(ex) => return Failure(ex)
    }
    val totalBatchCount = batchIterator.knownSize
    Using(ExecutionContext.fromExecutorService(Executors.newFixedThreadPool(batchSize))) {
      case given ExecutionContext => batchIterator
          .zipWithIndex
          .map { (batch, index) =>
            logger.info(s"EXIF migration: Processing batch ${index + 1} of $totalBatchCount (batch size = $batchSize)")

            val batchFuture = Future.traverse {
              batch
                .filter(meta => meta.id.nonEmpty && meta.images.exists(_.originalDate.isEmpty))
                .flatMap(meta => meta.images.filter(_.originalDate.isEmpty).map(meta -> _))
            } { (imageMeta, imageFile) =>
              extractExifForImageFileAsync(imageMeta, imageFile)
            }

            val storeResultsFuture = batchFuture.map { results =>
              results
                .sequence
                .flatMap { metasWithFiles =>
                  metasWithFiles
                    .groupMap(_._1)(_._2)
                    .toSeq
                    .traverse { (imageMeta, updatedFiles) =>
                      val updatedFileMap   = updatedFiles.map(f => (f.fileName, f.language) -> f).toMap
                      val mergedImageFiles = imageMeta
                        .images
                        .map { existing =>
                          updatedFileMap.getOrElse((existing.fileName, existing.language), existing)
                        }
                      dbUtility.writeSession { case given DBSession =>
                        val updatedMeta = imageMeta.copy(images = mergedImageFiles)
                        imageRepository.update(updatedMeta, updatedMeta.id.get).map(_ => ())
                      }
                    }
                }
            }

            Try(Await.result(storeResultsFuture, 5.minutes)).flatten
          }
          .collectFirst { case Failure(ex) =>
            ex
          } match {
          case Some(ex) => Failure(ex)
          case None     => Success(())
        }
    }.flatten
  }

  private def extractExifForImageFileAsync(imageMeta: ImageMetaInformation, imageFile: ImageFileData)(using
      ExecutionContext
  ): Future[Try[(ImageMetaInformation, ImageFileData)]] = Future {
    imageStorage
      .getRaw(imageFile.fileName)
      .map { s3Object =>
        Using(s3Object.stream) { stream =>
          val exifData    = ExifUtil.extractExifDataFromStream(stream)
          val updatedFile = imageFile.copy(originalDate = ExifUtil.extractDate(exifData))
          imageMeta -> updatedFile
        }.getOrElse {
          logger.warn(
            s"EXIF migration: Failed to extract EXIF data for image due to error reading stream (imageMetaId = ${imageMeta.id.get}, fileName = ${imageFile.fileName})"
          )
          imageMeta -> imageFile
        }
      }
      .recoverWith {
        case ex: MissingBucketKeyException =>
          logger.warn(
            s"EXIF migration: Ignoring missing bucket object for image (imageMetaId = ${imageMeta.id.get}, fileName = ${imageFile.fileName})"
          )
          Success(imageMeta -> imageFile)
        case ex =>
          logger.error(
            s"EXIF migration: Failed to extract EXIF data for image (imageMetaId = ${imageMeta.id.get}, fileName = ${imageFile.fileName})",
            ex,
          )
          Failure(ex)
      }
  }

  private def moveImageAndVariants(image: ImageFileData, newFileName: String): Try[ImageFileData] = {
    val variantKeysToNewVariants = image
      .variants
      .map { variant =>
        variant.bucketKey -> variant.copy(bucketKey = ImageVariant.bucketKeyFor(newFileName, variant.size))
      }
    val variantKeysToNewKeys = variantKeysToNewVariants.map(entry => entry.fmap(_.bucketKey))
    val fileNameKeyToNewKey  = image.fileName -> newFileName

    imageStorage.moveObjects(variantKeysToNewKeys :+ fileNameKeyToNewKey) match {
      case Success(_)  => Success(image.copy(fileName = newFileName, variants = variantKeysToNewVariants.map(_._2)))
      case Failure(ex) => Failure(ex)
    }
  }
}

object WriteService {
  // See https://developers.google.com/speed/webp/docs/cwebp#options
  // For PNG images, we set the quality to the default value in cwebp
  // For JPEG and WebP images, we set the quality higher to reduce the effect of double compression
  private val baseWebpWriter: Try[WebpWriter]    = Try(WebpWriter.DEFAULT.nn.withMultiThread().nn.withM(6).nn)
  private val webpWriterForJpeg: Try[WebpWriter] = baseWebpWriter.map(_.withoutAlpha().nn.withQ(85).nn)
  private val webpWriterForPng: Try[WebpWriter]  = baseWebpWriter.map(_.withQ(75).nn)
  private val webpWriterForWebp: Try[WebpWriter] = baseWebpWriter.map(_.withQ(85).nn)

  def getWebpWriterForFormat(format: ProcessableImageFormat): Try[WebpWriter] = format match {
    case ProcessableImageFormat.Jpeg => webpWriterForJpeg
    case ProcessableImageFormat.Png  => webpWriterForPng
    case ProcessableImageFormat.Webp => webpWriterForWebp
  }

  private def fixedThreadPool(nThreads: Int): ExecutorService =
    new ThreadPoolExecutor(nThreads, nThreads, 0L, TimeUnit.MILLISECONDS, new LinkedBlockingQueue[Runnable]())
}
