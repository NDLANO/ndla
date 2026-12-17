/*
 * Part of NDLA image-api
 * Copyright (C) 2016 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.imageapi.service

import no.ndla.common.errors.{ValidationException, ValidationMessage}
import no.ndla.common.model.api.{CopyrightDTO, LicenseDTO, Missing, UpdateWith}
import no.ndla.common.model.domain.article.Copyright as DomainCopyright
import no.ndla.common.model.domain.{AiGenerated, ContributorType, UploadedFile}
import no.ndla.common.model.{NDLADate, api as commonApi, domain as common}
import no.ndla.imageapi.model.api.*
import no.ndla.imageapi.model.api.bulk.{
  BulkUploadInput,
  BulkUploadItemDTO,
  BulkUploadItemStatus,
  BulkUploadStateDTO,
  BulkUploadStatus,
}
import no.ndla.imageapi.model.domain
import no.ndla.imageapi.model.domain.{
  ImageContentType,
  ImageMetaInformation,
  ImageVariant,
  ImageVariantSize,
  ModelReleasedStatus,
}
import no.ndla.imageapi.{TestEnvironment, UnitSuite}
import no.ndla.common.auth.Permission.IMAGE_API_WRITE
import no.ndla.network.tapir.auth.TokenUser
import org.mockito.ArgumentCaptor
import no.ndla.testbase.NullSafeMockito
import no.ndla.testbase.NullSafeMockito.{any, atLeastOnce, eqTo, never, reset, times, verify, when}
import scalikejdbc.DBSession

import java.nio.file.{Files, Path}
import java.util.UUID
import java.util.concurrent.atomic.AtomicInteger
import scala.util.{Failure, Success}

class WriteServiceTest extends UnitSuite with TestEnvironment {
  override implicit lazy val writeService: WriteService         = new WriteService
  override implicit lazy val converterService: ConverterService = new ConverterService
  val newFileName                                               = "AbCdeF.mp3"
  val fileMock1: UploadedFile                                   = mock[UploadedFile]

  val newImageMeta: NewImageMetaInformationV2DTO = NewImageMetaInformationV2DTO(
    "title",
    Some("alt text"),
    CopyrightDTO(LicenseDTO("by", None, None), None, Seq.empty, Seq.empty, Seq.empty, None, None, false),
    Seq.empty,
    "",
    "en",
    Some(ModelReleasedStatus.YES),
    Some(AiGenerated.No),
    None,
  )
  val userId                        = "ndla124"
  val userWithWriteScope: TokenUser = TokenUser(userId, Set(IMAGE_API_WRITE), None)

  def updated(): NDLADate = NDLADate.of(2017, 4, 1, 12, 15, 32)

  val domainImageMeta: ImageMetaInformation =
    converterService.asDomainImageMetaInformationV2(newImageMeta, TokenUser.SystemUser)

  val multiLangImage = new ImageMetaInformation(
    id = Some(2),
    titles =
      List(domain.ImageTitle("nynorsk", "nn"), domain.ImageTitle("english", "en"), domain.ImageTitle("norsk", "und")),
    alttexts = List(),
    images = Seq(
      new domain.ImageFileData(
        fileName = "yolo.jpeg",
        size = 100,
        contentType = ImageContentType.Jpeg,
        dimensions = None,
        variants = Seq.empty,
        language = "nb",
        originalDate = None,
      )
    ),
    copyright = DomainCopyright("", None, List(), List(), List(), None, None, false),
    tags = List(),
    captions = List(),
    updatedBy = "ndla124",
    updated = updated(),
    created = updated(),
    createdBy = "ndla124",
    modelReleased = ModelReleasedStatus.YES,
    editorNotes = Seq.empty,
    inactive = false,
    aiGenerated = Some(AiGenerated.No),
    originalFiles = Seq.empty,
  )

  private def ndlaLogoVariants(fileName: String): Seq[ImageVariant] =
    Seq(ImageVariant.fromFileName(fileName, ImageVariantSize.Icon))

  override def beforeEach(): Unit = {
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg))
    val imageStream = TestData.ndlaLogoImageStream
    when(fileMock1.createStream()).thenReturn(imageStream.stream)
    when(fileMock1.fileSize).thenReturn(imageStream.contentLength)
    when(fileMock1.fileName).thenReturn(Some("file.jpg"))
    when(random.string(any)).thenCallRealMethod()

    reset(imageRepository)
    reset(imageIndexService)
    reset(imageStorage)
    reset(tagIndexService)
    when(imageRepository.insert(any[ImageMetaInformation])(using any[DBSession])).thenReturn(
      Success(domainImageMeta.copy(id = Some(1L)))
    )
  }

  test("uploadImageWithVariants should return Success if file upload succeeds") {
    when(imageStorage.objectExists(any[String])).thenReturn(false)
    when(imageStorage.uploadFromStream(any, any, any, any)).thenReturn(Success(newFileName))
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))
    when(random.string(any)).thenReturn("randomstring")
    val expectedImage = domain.UploadedImage(
      newFileName,
      fileMock1.fileSize,
      ImageContentType.Jpeg,
      Some(domain.ImageDimensions(189, 60)),
      ndlaLogoVariants("randomstring.jpg"),
      None,
    )

    val result = writeService.uploadImageWithVariants(fileMock1).failIfFailure
    // Should upload the original image and each variant
    verify(imageStorage, times(2)).uploadFromStream(any, any, any, any)

    result should equal(expectedImage)
  }

  test("uploadImageWithVariants should return Failure if file upload failed") {
    when(imageStorage.objectExists(any[String])).thenReturn(false)
    when(imageStorage.uploadFromStream(any, any, any, any)).thenReturn(Failure(new RuntimeException))
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))

    writeService.uploadImageWithVariants(fileMock1).isFailure should be(true)
  }

  test("storeNewImage should return Failure if upload failes") {
    when(validationService.validateImageFile(any)).thenReturn(None)
    when(imageStorage.uploadFromStream(any, any, any, any)).thenReturn(Failure(new RuntimeException))
    when(validationService.validate(any, any)).thenAnswer(i => {
      Success(i.nn.getArgument[ImageMetaInformation](0))
    })
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))

    writeService.storeNewImage(newImageMeta, fileMock1, Seq.empty, TokenUser.SystemUser).isFailure should be(true)
  }

  test("storeNewImage should return Failure if validation fails") {
    reset(imageRepository, imageIndexService, imageStorage)
    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any[ImageMetaInformation], eqTo(None))).thenReturn(
      Failure(new ValidationException(errors = Seq()))
    )
    when(imageStorage.uploadFromStream(any, any, any, any)).thenReturn(Success(newFileName))
    when(imageStorage.deleteObject(any)).thenReturn(Success(()))

    writeService.storeNewImage(newImageMeta, fileMock1, Seq.empty, TokenUser.SystemUser).isFailure should be(true)
    verify(imageRepository, times(0)).insert(any[ImageMetaInformation])(using any[DBSession])
    verify(imageIndexService, times(0)).indexDocument(any[ImageMetaInformation])
    verify(imageStorage, times(0)).uploadFromStream(any, any, any, any)
    verify(imageStorage, times(0)).deleteObject(any)
  }

  test("storeNewImage should return Failure if failed to insert into database") {
    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any[ImageMetaInformation], eqTo(None))).thenReturn(Success(domainImageMeta))
    when(imageStorage.uploadFromStream(any, any, any, any)).thenReturn(Success(newFileName))
    when(imageRepository.insert(any[ImageMetaInformation])(using any[DBSession])).thenReturn(
      Failure(new RuntimeException)
    )
    when(imageStorage.deleteObject(any)).thenReturn(Success(()))
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))

    writeService.storeNewImage(newImageMeta, fileMock1, Seq.empty, TokenUser.SystemUser).isFailure should be(true)
    verify(imageIndexService, times(0)).indexDocument(any[ImageMetaInformation])
    // Should upload original image and variant, but then delete due to DB failure
    verify(imageStorage, times(2)).uploadFromStream(any, any, any, any)
    verify(imageStorage, times(1)).deleteObject(any)
  }

  test("storeNewImage should return Failure if failed to index image metadata") {
    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any[ImageMetaInformation], eqTo(None))).thenReturn(Success(domainImageMeta))
    when(imageStorage.uploadFromStream(any, any, any, any)).thenReturn(Success(newFileName))
    when(imageIndexService.indexDocument(any[ImageMetaInformation])).thenReturn(Failure(new RuntimeException))
    when(imageStorage.deleteObject(any)).thenReturn(Success(()))
    when(imageStorage.deleteObjects(any)).thenReturn(Success(()))
    when(imageRepository.insert(any)(using any)).thenReturn(Success(domainImageMeta.copy(id = Some(100L))))
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))

    val result = writeService.storeNewImage(newImageMeta, fileMock1, Seq.empty, TokenUser.SystemUser)
    result.isFailure should be(true)
    verify(imageRepository, times(1)).insert(any[ImageMetaInformation])(using any[DBSession])
    verify(imageStorage, times(1)).deleteObject(any[String])
  }

  test("storeNewImage should return Failure if failed to index tag metadata") {
    val afterInsert = domainImageMeta.copy(id = Some(1))
    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any[ImageMetaInformation], eqTo(None))).thenReturn(Success(domainImageMeta))
    when(imageStorage.uploadFromStream(any, any, any, any)).thenReturn(Success(newFileName))
    when(imageIndexService.indexDocument(any[ImageMetaInformation])).thenReturn(Success(afterInsert))
    when(tagIndexService.indexDocument(any[ImageMetaInformation])).thenReturn(Failure(new RuntimeException))
    when(imageStorage.deleteObject(any)).thenReturn(Success(()))
    when(imageStorage.deleteObjects(any)).thenReturn(Success(()))
    when(imageRepository.insert(any)(using any)).thenReturn(Success(afterInsert))
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))

    writeService.storeNewImage(newImageMeta, fileMock1, Seq.empty, TokenUser.SystemUser).isFailure should be(true)
    verify(imageRepository, times(1)).insert(any[ImageMetaInformation])(using any[DBSession])
    verify(imageStorage, times(1)).deleteObject(any[String])
    verify(imageIndexService, times(1)).deleteDocument(eqTo(1L))
  }

  test("storeNewImage should return Success if creation of new image file succeeded") {
    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any[ImageMetaInformation], eqTo(None))).thenAnswer(i =>
      Success(i.nn.getArgument(0))
    )
    when(imageStorage.uploadFromStream(any, any, any, any)).thenReturn(Success(newFileName))
    when(imageRepository.insert(any[ImageMetaInformation])(using any)).thenAnswer(i =>
      Success(i.nn.getArgument(0).asInstanceOf[ImageMetaInformation].copy(id = Some(1)))
    )
    when(imageIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i => Success(i.nn.getArgument(0)))
    when(tagIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i => Success(i.nn.getArgument(0)))
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))
    when(random.string(any)).thenReturn("randomstring")
    val expectedImageFile = domain.ImageFileData(
      fileName = newFileName,
      size = fileMock1.fileSize,
      contentType = ImageContentType.Jpeg,
      dimensions = Some(domain.ImageDimensions(189, 60)),
      variants = ndlaLogoVariants("randomstring.jpg"),
      language = "en",
      originalDate = None,
    )
    val expectedImageMeta = domainImageMeta.copy(id = Some(1), images = Seq(expectedImageFile))

    val result = writeService.storeNewImage(newImageMeta, fileMock1, Seq.empty, TokenUser.SystemUser).failIfFailure

    result should be(expectedImageMeta)

    verify(imageRepository, times(1)).insert(any[ImageMetaInformation])(using any[DBSession])
    verify(imageIndexService, times(1)).indexDocument(any[ImageMetaInformation])
    verify(tagIndexService, times(1)).indexDocument(any[ImageMetaInformation])
  }

  test("copyImage should create an image file for every language, so deleting one language keeps the rest intact") {
    val imageId  = 4444L
    val copyId   = 4445L
    val existing = multiLangImage.copy(
      id = Some(imageId),
      titles = List(domain.ImageTitle("norsk", "nb"), domain.ImageTitle("english", "en")),
      images = Seq(multiLangImage.images.head.copy(language = "nb")),
    )

    when(clock.now()).thenReturn(updated())
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))
    when(imageRepository.withId(imageId)).thenReturn(Success(Some(existing)))
    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any[ImageMetaInformation], any[Option[ImageMetaInformation]])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )
    when(imageStorage.objectExists(any[String])).thenReturn(false)
    when(imageStorage.uploadFromStream(any, any, any, any)).thenReturn(Success(newFileName))
    when(imageStorage.deleteObject(any[String])).thenReturn(Success(()))
    when(imageStorage.deleteObjects(any)).thenReturn(Success(()))
    when(imageRepository.insert(any[ImageMetaInformation])(using any[DBSession])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0).nn.copy(id = Some(copyId)))
    )
    when(imageRepository.update(any[ImageMetaInformation], eqTo(copyId))(using any[DBSession])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )
    when(imageIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )
    when(tagIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )

    val copied = writeService.copyImage(imageId, fileMock1, userWithWriteScope).failIfFailure
    copied.images.map(_.language).toSet should be(Set("nb", "en"))
    copied.images.map(_.fileName).distinct.size should be(1)

    when(imageRepository.withId(copyId)).thenReturn(Success(Some(copied)))
    val afterDelete = writeService.deleteImageLanguageVersion(copyId, "nb", userWithWriteScope).failIfFailure.get

    afterDelete.images.map(_.language) should be(Seq("en"))
    verify(imageStorage, times(0)).deleteObject(any[String])
  }

  test("getFileExtension returns the extension") {
    writeService.getFileExtension("image.jpg") should equal(Some(".jpg"))
    writeService.getFileExtension("ima.ge.jpg") should equal(Some(".jpg"))
    writeService.getFileExtension(".jpeg") should equal(Some(".jpeg"))
  }

  test("getFileExtension returns None if no extension was found") {
    writeService.getFileExtension("image-jpg") should equal(None)
    writeService.getFileExtension("jpeg") should equal(None)
  }

  test("converter to domain should set updatedBy from authUser and updated date") {
    val tokenUser = TokenUser("ndla54321", Set(IMAGE_API_WRITE), None)
    when(clock.now()).thenReturn(updated())
    val domain = converterService.asDomainImageMetaInformationV2(newImageMeta, tokenUser)
    domain.updatedBy should equal("ndla54321")
    domain.updated should equal(updated())
  }

  test("mergeImageMeta should append a new language if language not already exists") {
    val date = NDLADate.now()
    when(clock.now()).thenReturn(date)
    val user          = "ndla124"
    val existing      = TestData.elg.copy(updated = date, updatedBy = user)
    val existingImage = existing.images.head
    val toUpdate      = UpdateImageMetaInformationDTO(
      "en",
      Some("Title"),
      UpdateWith("AltText"),
      None,
      None,
      None,
      None,
      None,
      None,
      None,
      None,
    )
    val expectedResult = existing.copy(
      titles = List(existing.titles.head, domain.ImageTitle("Title", "en")),
      images = List(existingImage, existingImage.copy(language = "en")),
      alttexts = List(existing.alttexts.head, domain.ImageAltText("AltText", "en")),
      editorNotes = Seq(domain.EditorNote(date, user, "Added new language 'en'.")),
    )

    val result = writeService.mergeImageMeta(existing, toUpdate, userWithWriteScope).failIfFailure

    result should be(expectedResult)
  }

  test("mergeImageMeta overwrite a languages if specified language already exist in cover") {
    val date = NDLADate.now()
    when(clock.now()).thenReturn(date)
    val user     = "ndla124"
    val existing = TestData.elg.copy(updated = date, updatedBy = user)
    val toUpdate = UpdateImageMetaInformationDTO(
      "nb",
      Some("Title"),
      UpdateWith("AltText"),
      None,
      None,
      None,
      None,
      None,
      None,
      None,
      None,
    )
    val expectedResult = existing.copy(
      titles = List(domain.ImageTitle("Title", "nb")),
      alttexts = List(domain.ImageAltText("AltText", "nb")),
      editorNotes = Seq(domain.EditorNote(date, user, "Updated image data.")),
    )

    val result = writeService.mergeImageMeta(existing, toUpdate, userWithWriteScope).failIfFailure

    result should be(expectedResult)
  }

  test("mergeImageMeta updates optional values if specified") {
    val date = NDLADate.now()
    when(clock.now()).thenReturn(date)
    val user     = "ndla124"
    val existing = TestData.elg.copy(updated = date, updatedBy = user)
    val toUpdate = UpdateImageMetaInformationDTO(
      "nb",
      Some("Title"),
      UpdateWith("AltText"),
      Some(
        CopyrightDTO(
          LicenseDTO("testLic", Some("License for testing"), None),
          Some("test"),
          List(commonApi.AuthorDTO(ContributorType.Originator, "Testerud")),
          List(),
          List(),
          None,
          None,
          false,
        )
      ),
      Some(List("a", "b", "c")),
      Some("Caption"),
      Some(ModelReleasedStatus.NO),
      Some(true),
      None,
      None,
      None,
    )
    val expectedResult = existing.copy(
      titles = List(domain.ImageTitle("Title", "nb")),
      alttexts = List(domain.ImageAltText("AltText", "nb")),
      copyright = DomainCopyright(
        "testLic",
        Some("test"),
        List(common.Author(ContributorType.Originator, "Testerud")),
        List(),
        List(),
        None,
        None,
        false,
      ),
      tags = List(common.Tag(List("a", "b", "c"), "nb")),
      captions = List(domain.ImageCaption("Caption", "nb")),
      modelReleased = ModelReleasedStatus.NO,
      editorNotes = Seq(domain.EditorNote(date, "ndla124", "Updated image data.")),
      inactive = true,
    )

    val result = writeService.mergeImageMeta(existing, toUpdate, userWithWriteScope).failIfFailure

    result should be(expectedResult)
  }

  test("mergeImageMeta adds imagefile for language if it doesn't exist already") {
    val date = NDLADate.now()
    when(clock.now()).thenReturn(date)
    val imageId = 1L
    val user    = "ndla124"
    val image   = domain.ImageFileData(
      fileName = "yo.jpg",
      size = 123,
      contentType = ImageContentType.Jpeg,
      dimensions = Some(domain.ImageDimensions(10, 10)),
      variants = Seq.empty,
      language = "nb",
      originalDate = None,
    )
    val existing = TestData
      .elg
      .copy(
        id = Some(imageId),
        titles = Seq(domain.ImageTitle("yo", "nb"), domain.ImageTitle("hey", "nn")),
        updated = date,
        updatedBy = user,
        images = Seq(image),
      )
    val toUpdate       = UpdateImageMetaInformationDTO("nn", None, Missing, None, None, None, None, None, None, None, None)
    val expectedResult = existing.copy(images = Seq(image, image.copy(language = "nn")))

    val result = writeService.mergeImageMeta(existing, toUpdate, userWithWriteScope).failIfFailure

    result should be(expectedResult)
  }

  test("that deleting image deletes database entry, s3 object, and indexed document") {
    reset(imageRepository)
    reset(imageStorage)
    reset(imageIndexService)
    reset(tagIndexService)

    val imageId         = 4444.toLong
    val domainWithImage = domainImageMeta.copy(images =
      Seq(
        domain.ImageFileData(
          fileName = newFileName,
          size = 1024,
          contentType = ImageContentType.Jpeg,
          dimensions = Some(domain.ImageDimensions(189, 60)),
          variants = Seq.empty,
          language = "nb",
          originalDate = None,
        )
      )
    )

    when(imageRepository.withId(imageId)).thenReturn(Success(Some(domainWithImage)))
    when(imageRepository.delete(eqTo(imageId))(using any[DBSession])).thenReturn(Success(1))
    when(imageStorage.deleteObject(any[String])).thenReturn(Success(()))
    when(imageStorage.deleteObjects(any)).thenReturn(Success(()))
    when(imageIndexService.deleteDocument(any[Long])).thenAnswer(i => Success(i.nn.getArgument[Long](0)))
    when(tagIndexService.deleteDocument(any[Long])).thenAnswer(i => Success(i.nn.getArgument[Long](0)))

    writeService.deleteImageAndFiles(imageId)

    verify(imageStorage, times(1)).deleteObject(domainWithImage.images.head.fileName)
    verify(imageIndexService, times(1)).deleteDocument(imageId)
    verify(tagIndexService, times(1)).deleteDocument(imageId)
    verify(imageRepository, times(1)).delete(eqTo(imageId))(using any[DBSession])
  }

  test("That deleting language version deletes language") {
    reset(imageRepository)
    reset(imageStorage)
    reset(imageIndexService)
    reset(tagIndexService)

    val date = NDLADate.now()
    val user = "ndla124"

    when(clock.now()).thenReturn(date)

    val imageId       = 5555.toLong
    val image         = multiLangImage.copy(id = Some(imageId))
    val expectedImage = image.copy(
      titles = List(domain.ImageTitle("english", "en"), domain.ImageTitle("norsk", "und")),
      editorNotes = image.editorNotes :+ domain.EditorNote(date, user, "Deleted language 'nn'."),
    )

    when(imageRepository.withId(imageId)).thenReturn(Success(Some(image)))
    when(imageRepository.update(any[ImageMetaInformation], eqTo(imageId))(using any)).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )
    when(validationService.validate(any[ImageMetaInformation], any[Option[ImageMetaInformation]])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )
    when(imageIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )
    when(tagIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )

    writeService.deleteImageLanguageVersionV2(imageId, "nn", userWithWriteScope)

    verify(imageRepository, times(1)).update(eqTo(expectedImage), eqTo(imageId))(using any)
  }

  test("That deleting last language version deletes entire image") {
    reset(imageRepository)
    reset(imageStorage)
    reset(imageIndexService)
    reset(tagIndexService)

    val imageId = 6666.toLong
    val image   = multiLangImage.copy(
      id = Some(imageId),
      titles = List(domain.ImageTitle("english", "en")),
      captions = List(domain.ImageCaption("english", "en")),
      tags = Seq(common.Tag(Seq("eng", "elsk"), "en")),
      alttexts = Seq(domain.ImageAltText("english", "en")),
      images = Seq(TestData.bjorn.images.head.copy(language = "en")),
    )

    when(imageRepository.withId(imageId)).thenReturn(Success(Some(image)))
    when(imageRepository.delete(eqTo(imageId))(using any[DBSession])).thenReturn(Success(1))
    when(imageStorage.deleteObject(any[String])).thenReturn(Success(()))
    when(imageStorage.deleteObjects(any)).thenReturn(Success(()))
    when(imageIndexService.deleteDocument(any[Long])).thenAnswer(i => Success(i.nn.getArgument[Long](0)))
    when(tagIndexService.deleteDocument(any[Long])).thenAnswer(i => Success(i.nn.getArgument[Long](0)))

    writeService.deleteImageLanguageVersionV2(imageId, "en", userWithWriteScope)

    verify(imageStorage, times(1)).deleteObject(image.images.head.fileName)
    verify(imageIndexService, times(1)).deleteDocument(imageId)
    verify(tagIndexService, times(1)).deleteDocument(imageId)
    verify(imageRepository, times(1)).delete(eqTo(imageId))(using any[DBSession])
  }

  test("That updating image file with multiple same filepaths does not override filepath") {
    reset(validationService)
    reset(imageRepository)
    reset(imageStorage)
    val imageId  = 100L
    val coolDate = NDLADate.now()
    val upd      = UpdateImageMetaInformationDTO(
      language = "nb",
      title = Some("new title"),
      alttext = Missing,
      copyright = None,
      tags = None,
      caption = None,
      modelReleased = None,
      inactive = None,
      aiGenerated = None,
      originalFiles = None,
      newOriginalFiles = None,
    )
    val image = domain.ImageFileData(
      fileName = "apekatt.jpg",
      size = 100,
      contentType = ImageContentType.Jpeg,
      dimensions = None,
      variants = Seq.empty,
      language = "nb",
      originalDate = None,
    )

    val dbImage = TestData
      .bjorn
      .copy(
        images = Seq(image.copy(language = "nn"), image.copy(language = "nb")),
        updated = coolDate,
        updatedBy = "ndla124",
      )

    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any, any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(imageRepository.withId(imageId)).thenReturn(Success(Some(dbImage)))
    when(imageRepository.update(any, any)(using any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(imageStorage.moveObjects(any)).thenReturn(Success(()))
    when(imageStorage.uploadFromStream(any, any, any, any)).thenAnswer(i => {
      Success(i.nn.getArgument[String](0))
    })
    when(imageIndexService.indexDocument(any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(tagIndexService.indexDocument(any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(clock.now()).thenReturn(coolDate)
    when(imageStorage.objectExists(any)).thenReturn(false)
    when(random.string(any)).thenReturn("randomstring")
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))

    val expectedResult = dbImage.copy(
      titles = Seq(domain.ImageTitle("new title", "nb")),
      images = Seq(
        image.copy(language = "nn"),
        image.copy(
          fileName = "randomstring.jpg",
          size = fileMock1.fileSize,
          dimensions = Some(domain.ImageDimensions(189, 60)),
          variants = ndlaLogoVariants("randomstring.jpg"),
          language = "nb",
        ),
      ),
      editorNotes = List(
        domain.EditorNote(coolDate, "ndla124", "Updated image file for 'nb' language."),
        domain.EditorNote(coolDate, "ndla124", "Updated image data."),
      ),
    )

    val result = writeService
      .updateImageAndFile(imageId, upd, Some(fileMock1), Seq.empty, userWithWriteScope)
      .failIfFailure
    result should be(expectedResult)

    verify(imageStorage, times(2)).uploadFromStream(any, any, any, any)
    verify(imageStorage, times(0)).deleteObject(any)
    verify(imageStorage, times(0)).moveObjects(any)
    verify(imageRepository, times(1)).update(any, any)(using any)
  }

  test("That uploading image for a new language just adds a new one") {
    reset(validationService)
    reset(imageRepository)
    reset(imageStorage)
    val imageId  = 100L
    val coolDate = NDLADate.now()
    val upd      = UpdateImageMetaInformationDTO(
      language = "nb",
      title = Some("new title"),
      alttext = Missing,
      copyright = None,
      tags = None,
      caption = None,
      modelReleased = None,
      inactive = None,
      aiGenerated = None,
      originalFiles = None,
      newOriginalFiles = None,
    )
    val image = domain.ImageFileData(
      fileName = "apekatt.jpg",
      size = 100,
      contentType = ImageContentType.Jpeg,
      dimensions = None,
      variants = Seq.empty,
      language = "nb",
      originalDate = None,
    )

    val dbImage = TestData
      .bjorn
      .copy(images = Seq(image.copy(language = "nn")), updated = coolDate, updatedBy = "ndla124")

    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any, any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(imageRepository.withId(imageId)).thenReturn(Success(Some(dbImage)))
    when(imageRepository.update(any, any)(using any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(imageStorage.moveObjects(any)).thenReturn(Success(()))
    when(imageStorage.uploadFromStream(any, any, any, any)).thenAnswer(i => {
      Success(i.nn.getArgument[String](0))
    })
    when(imageIndexService.indexDocument(any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(tagIndexService.indexDocument(any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(clock.now()).thenReturn(coolDate)
    when(imageStorage.objectExists(any)).thenReturn(false)
    when(random.string(any)).thenReturn("randomstring")
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))

    val expectedResult = dbImage.copy(
      titles = Seq(domain.ImageTitle("new title", "nb")),
      images = Seq(
        image.copy(language = "nn"),
        image.copy(
          fileName = "randomstring.jpg",
          size = fileMock1.fileSize,
          dimensions = Some(domain.ImageDimensions(189, 60)),
          variants = ndlaLogoVariants("randomstring.jpg"),
          language = "nb",
        ),
      ),
      editorNotes = List(
        domain.EditorNote(coolDate, "ndla124", "Updated image file for 'nb' language."),
        domain.EditorNote(coolDate, "ndla124", "Updated image data."),
      ),
    )

    val result = writeService
      .updateImageAndFile(imageId, upd, Some(fileMock1), Seq.empty, userWithWriteScope)
      .failIfFailure
    result should be(expectedResult)

    verify(imageStorage, times(2)).uploadFromStream(any, any, any, any)
    verify(imageStorage, times(0)).deleteObject(any)
    verify(imageStorage, times(0)).moveObjects(any)
    verify(imageRepository, times(1)).update(any, any)(using any)
  }

  test("Deleting language version should delete file if only used by that language") {
    reset(validationService)
    reset(imageRepository)
    reset(imageStorage)
    val imageId  = 100L
    val coolDate = NDLADate.now()

    val image = domain.ImageFileData(
      fileName = "apekatt.jpg",
      size = 100,
      contentType = ImageContentType.Jpeg,
      dimensions = None,
      variants = Seq.empty,
      language = "nb",
      originalDate = None,
    )

    val dbImage = TestData
      .bjorn
      .copy(
        titles = Seq(domain.ImageTitle("hei nb", "nb"), domain.ImageTitle("hei nn", "nn")),
        images = Seq(
          image.copy(fileName = "hello-nb.jpg", language = "nb"),
          image.copy(fileName = "hello-nn.jpg", language = "nn"),
        ),
        updated = coolDate,
        updatedBy = "ndla124",
      )

    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any, any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(imageRepository.withId(imageId)).thenReturn(Success(Some(dbImage)))
    when(imageRepository.update(any, any)(using any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(imageStorage.uploadFromStream(any, any, any, any)).thenAnswer(i => {
      Success(i.nn.getArgument[String](1))
    })
    when(imageIndexService.indexDocument(any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(tagIndexService.indexDocument(any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(clock.now()).thenReturn(coolDate)
    when(imageStorage.objectExists(any)).thenReturn(false)
    when(random.string(any)).thenReturn("randomstring")
    when(imageStorage.deleteObject(any)).thenReturn(Success(()))
    when(imageStorage.deleteObjects(any)).thenReturn(Success(()))

    val expectedResult = dbImage.copy(
      titles = Seq(domain.ImageTitle("hei nb", "nb")),
      images = Seq(image.copy(fileName = "hello-nb.jpg", language = "nb")),
      editorNotes = Seq(domain.EditorNote(coolDate, "ndla124", "Deleted language 'nn'.")),
    )

    val result = writeService.deleteImageLanguageVersion(imageId, "nn", userWithWriteScope)
    result should be(Success(Some(expectedResult)))

    verify(imageStorage, times(0)).uploadFromStream(any, any, any, any)
    verify(imageStorage, times(1)).deleteObject(eqTo("hello-nn.jpg"))
    verify(imageRepository, times(1)).update(any, any)(using any)
  }

  test("Deleting language version should not delete file if it used by more languages") {
    reset(validationService)
    reset(imageRepository)
    reset(imageStorage)
    val imageId  = 100L
    val coolDate = NDLADate.now()

    val image = domain.ImageFileData(
      fileName = "apekatt.jpg",
      size = 100,
      contentType = ImageContentType.Jpeg,
      dimensions = None,
      variants = Seq.empty,
      language = "nb",
      originalDate = None,
    )

    val dbImage = TestData
      .bjorn
      .copy(
        titles = Seq(domain.ImageTitle("hei nb", "nb"), domain.ImageTitle("hei nn", "nn")),
        images = Seq(
          image.copy(fileName = "hello-shared.jpg", language = "nb"),
          image.copy(fileName = "hello-shared.jpg", language = "nn"),
        ),
        updated = coolDate,
        updatedBy = "ndla124",
      )

    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any, any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(imageRepository.withId(imageId)).thenReturn(Success(Some(dbImage)))
    when(imageRepository.update(any, any)(using any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(imageStorage.uploadFromStream(any, any, any, any)).thenAnswer(i => {
      Success(i.nn.getArgument[String](1))
    })
    when(imageIndexService.indexDocument(any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(tagIndexService.indexDocument(any)).thenAnswer(i => {
      Success(i.nn.getArgument[domain.ImageMetaInformation](0))
    })
    when(clock.now()).thenReturn(coolDate)
    when(imageStorage.objectExists(any)).thenReturn(false)
    when(random.string(any)).thenReturn("randomstring")
    when(imageStorage.deleteObject(any)).thenReturn(Success(()))

    val expectedResult = dbImage.copy(
      titles = Seq(domain.ImageTitle("hei nb", "nb")),
      images = Seq(image.copy(fileName = "hello-shared.jpg", language = "nb")),
      editorNotes = Seq(domain.EditorNote(coolDate, "ndla124", "Deleted language 'nn'.")),
    )

    val result = writeService.deleteImageLanguageVersion(imageId, "nn", userWithWriteScope)
    result should be(Success(Some(expectedResult)))

    verify(imageStorage, times(0)).uploadFromStream(any, any, any, any)
    verify(imageStorage, times(0)).deleteObject(any)
    verify(imageRepository, times(1)).update(any, any)(using any)
  }

  test("That mergeDeletableLanguageFields works as expected") {
    val existing = Seq(domain.ImageTitle("Hei", "nb"), domain.ImageTitle("Hå", "nn"), domain.ImageTitle("Ho", "en"))

    writeService.mergeDeletableLanguageFields[domain.ImageTitle](
      existing,
      Right(Some(domain.ImageTitle("Yop", "nb"))),
      "nb",
    ) should be(Seq(domain.ImageTitle("Hå", "nn"), domain.ImageTitle("Ho", "en"), domain.ImageTitle("Yop", "nb")))

    writeService.mergeDeletableLanguageFields(existing, Right(None), "nb") should be(existing)

    writeService.mergeDeletableLanguageFields(existing, Left(null), "nb") should
      be(Seq(domain.ImageTitle("Hå", "nn"), domain.ImageTitle("Ho", "en")))

  }

  test("That uploading valid JPEG should generate image variants of multiple sizes") {
    when(imageStorage.objectExists(any[String])).thenReturn(false)
    when(imageStorage.uploadFromStream(any, any, any, any)).thenAnswer(i => Success(i.nn.getArgument(0)))
    val expectedDimensions   = domain.ImageDimensions(640, 426)
    val expectedVariantSizes = ImageVariantSize.forDimensions(expectedDimensions)
    expectedVariantSizes.size should be > 0

    val domain.UploadedImage(fileName, _, _, dimensions, variants, originalDate) = writeService
      .uploadImageWithVariants(TestData.childrensImageUploadedFile)
      .failIfFailure

    // Should be called once for original image + once for each variant
    verify(imageStorage, times(expectedVariantSizes.size + 1)).uploadFromStream(any, any, any, any)
    dimensions should equal(Some(expectedDimensions))
    variants.size should equal(expectedVariantSizes.size)
    variants.foreach { variant =>
      variant.bucketKey should be(s"$fileName/${variant.size.entryName}.webp")
    }
    originalDate should be(None)
  }

  private def setupHappyPathStoreNewImage(): Unit = {
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))
    when(fileMock1.createStream()).thenAnswer(_ => TestData.ndlaLogoImageStream.stream)
    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any[ImageMetaInformation], any)).thenAnswer(i => Success(i.nn.getArgument(0)))
    when(imageStorage.objectExists(any[String])).thenReturn(false)
    when(imageStorage.uploadFromStream(any, any, any, any)).thenAnswer(i => Success(i.nn.getArgument(0)))
    when(imageRepository.insert(any[ImageMetaInformation])(using any[DBSession])).thenAnswer(i =>
      Success(i.nn.getArgument(0).asInstanceOf[ImageMetaInformation].copy(id = Some(1L)))
    )
    when(imageIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i => Success(i.nn.getArgument(0)))
    when(tagIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i => Success(i.nn.getArgument(0)))
  }

  private def stagingDirFor(uploadId: UUID): Path = Files.createTempDirectory(s"image-bulk-upload-test-$uploadId-").nn

  private def bulkInitialState(items: List[BulkUploadInput]): BulkUploadStateDTO = BulkUploadStateDTO(
    status = BulkUploadStatus.Pending,
    total = items.size,
    completed = 0,
    failed = 0,
    items = items.map { item =>
      BulkUploadItemDTO(item.file.fileName, BulkUploadItemStatus.Pending, None, None)
    },
    error = None,
  )

  test("batchStoreImages persists initial state and submits work to the executor") {
    val uploadId   = UUID.randomUUID().nn
    val stagingDir = stagingDirFor(uploadId)
    val states     = scala.collection.mutable.ListBuffer.empty[BulkUploadStateDTO]
    reset(bulkUploadStore)
    when(bulkUploadStore.set(any[UUID], any[BulkUploadStateDTO])).thenAnswer { i =>
      states.synchronized {
        states += i.nn.getArgument[BulkUploadStateDTO](1).nn
      }
      Success(())
    }
    setupHappyPathStoreNewImage()

    val result = writeService.batchStoreImages(
      uploadId,
      List(BulkUploadInput(newImageMeta, fileMock1)),
      stagingDir,
      userWithWriteScope,
    )

    result should be(Success(()))

    // The worker runs on a background executor. Wait for it to finish so it does not race with the next test's
    // beforeEach stubbing of fileMock1 (mockito's `when(...).thenReturn(...)` tracking is not thread-safe).
    blockUntil(() =>
      states.synchronized {
        states.lastOption.exists(s => s.status == BulkUploadStatus.Complete || s.status == BulkUploadStatus.Failed)
      }
    )

    val captor: ArgumentCaptor[BulkUploadStateDTO] = ArgumentCaptor.forClass(classOf[BulkUploadStateDTO]).nn
    verify(bulkUploadStore, atLeastOnce).set(eqTo(uploadId), NullSafeMockito.capture(captor))
    val firstState = captor.getAllValues.nn.get(0).nn
    firstState.status should be(BulkUploadStatus.Pending)
    firstState.total should be(1)
    firstState.completed should be(0)
    firstState.items.head.fileName should be(fileMock1.fileName)
  }

  test("runBulkUpload marks the session as Complete on success and cleans up the staging dir") {
    val uploadId   = UUID.randomUUID().nn
    val stagingDir = stagingDirFor(uploadId)
    val sentinel   = Files.createFile(stagingDir.resolve("sentinel.txt"))
    val items      = List(BulkUploadInput(newImageMeta, fileMock1), BulkUploadInput(newImageMeta, fileMock1))
    val states     = scala.collection.mutable.ListBuffer.empty[BulkUploadStateDTO]
    reset(bulkUploadStore)
    when(bulkUploadStore.set(any[UUID], any[BulkUploadStateDTO])).thenAnswer { i =>
      states += i.nn.getArgument[BulkUploadStateDTO](1).nn
      Success(())
    }
    setupHappyPathStoreNewImage()

    writeService.runBulkUpload(uploadId, items, stagingDir, userWithWriteScope, bulkInitialState(items))

    val finalState = states.last
    finalState.status should be(BulkUploadStatus.Complete)
    finalState.completed should be(2)
    finalState.failed should be(0)
    finalState.items.foreach(item => item.status should be(BulkUploadItemStatus.Done))
    finalState.items.foreach(item => item.image should not be None)
    Files.exists(sentinel) should be(false)
    Files.exists(stagingDir) should be(false)
  }

  test("runBulkUpload rolls back already-stored images and marks Failed on error") {
    val uploadId    = UUID.randomUUID().nn
    val stagingDir  = stagingDirFor(uploadId)
    val items       = List(BulkUploadInput(newImageMeta, fileMock1), BulkUploadInput(newImageMeta, fileMock1))
    val storeStates = scala.collection.mutable.ListBuffer.empty[BulkUploadStateDTO]

    reset(bulkUploadStore)
    when(bulkUploadStore.set(any[UUID], any[BulkUploadStateDTO])).thenAnswer { i =>
      storeStates += i.nn.getArgument[BulkUploadStateDTO](1).nn
      Success(())
    }

    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))
    when(fileMock1.createStream()).thenAnswer(_ => TestData.ndlaLogoImageStream.stream)
    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validate(any[ImageMetaInformation], any)).thenAnswer(i => Success(i.nn.getArgument(0)))
    when(imageStorage.objectExists(any[String])).thenReturn(false)
    when(imageStorage.uploadFromStream(any, any, any, any)).thenAnswer(i => Success(i.nn.getArgument(0)))
    when(imageStorage.deleteObject(any)).thenReturn(Success(()))
    when(imageStorage.deleteObjects(any)).thenReturn(Success(()))
    when(imageIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i => Success(i.nn.getArgument(0)))
    when(imageIndexService.deleteDocument(any[Long])).thenAnswer(i => Success(i.nn.getArgument(0)))
    when(tagIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i => Success(i.nn.getArgument(0)))
    when(tagIndexService.deleteDocument(any[Long])).thenAnswer(i => Success(i.nn.getArgument(0)))

    val insertCount = new AtomicInteger(0)
    when(imageRepository.insert(any[ImageMetaInformation])(using any[DBSession])).thenAnswer { i =>
      if (insertCount.incrementAndGet() == 1) Success(i.nn.getArgument[ImageMetaInformation](0).nn.copy(id = Some(42L)))
      else Failure(new RuntimeException("boom"))
    }
    when(imageRepository.withId(eqTo(42L))).thenAnswer(_ =>
      Success(Some(domainImageMeta.copy(id = Some(42L), images = Seq(TestData.clownfishFileData))))
    )
    when(imageRepository.delete(eqTo(42L))).thenReturn(Success(42L))

    writeService.runBulkUpload(uploadId, items, stagingDir, userWithWriteScope, bulkInitialState(items))

    val finalState = storeStates.last
    finalState.status should be(BulkUploadStatus.Failed)
    finalState.completed should be(1)
    finalState.failed should be(1)
    finalState.error should not be None
    // Items run in parallel, so either one may be the one that hit the failing insert; just assert one of each
    finalState.items.count(_.status == BulkUploadItemStatus.Done) should be(1)
    finalState.items.count(_.status == BulkUploadItemStatus.Failed) should be(1)

    // The inserted image was rolled back via deleteImageAndFiles
    verify(imageRepository, times(1)).delete(eqTo(42L))
    Files.exists(stagingDir) should be(false)
  }

  private val originalFileMock: UploadedFile = mock[UploadedFile]
  private val originalsDate: NDLADate        = NDLADate.of(2026, 12, 17, 12, 0, 0)

  private def existingOriginalFile(name: String, note: Option[String]): domain.OriginalImageFile = domain
    .OriginalImageFile(
      id = UUID.randomUUID().nn,
      bucketKey = s"originals/$name",
      fileName = name,
      size = 10,
      contentType = ImageContentType.Jpeg,
      dimensions = None,
      note = note,
      uploadedBy = "someone",
      uploaded = updated(),
    )

  private def setupOriginalFileUpload(): Unit = {
    reset(originalFileMock, imageStorage, validationService)
    when(originalFileMock.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))
    when(originalFileMock.createStream()).thenAnswer(_ => TestData.ndlaLogoImageStream.stream)
    when(originalFileMock.fileSize).thenReturn(TestData.ndlaLogoImageStream.contentLength)
    when(originalFileMock.fileName).thenReturn(Some("uten-tekst.jpg"))
    when(fileMock1.contentType).thenReturn(Some(ImageContentType.Jpeg.toString))

    when(clock.now()).thenReturn(originalsDate)
    when(random.string(any)).thenReturn("randomstring")
    when(validationService.validateImageFile(any)).thenReturn(None)
    when(validationService.validateNewOriginalFile(any, any)).thenReturn(Seq.empty)
    when(validationService.validate(any[ImageMetaInformation], any[Option[ImageMetaInformation]])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )
    when(imageStorage.objectExists(any[String])).thenReturn(false)
    when(imageStorage.uploadFromStream(any, any, any, any)).thenAnswer(i => Success(i.nn.getArgument[String](0)))
    when(imageStorage.deleteObject(any[String])).thenReturn(Success(()))
    when(imageStorage.deleteObjects(any)).thenReturn(Success(()))
    when(imageRepository.insert(any[ImageMetaInformation])(using any[DBSession])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0).nn.copy(id = Some(1L)))
    )
    when(imageRepository.update(any[ImageMetaInformation], any[Long])(using any[DBSession])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )
    when(imageIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )
    when(tagIndexService.indexDocument(any[ImageMetaInformation])).thenAnswer(i =>
      Success(i.nn.getArgument[ImageMetaInformation](0))
    )
  }

  test("storeNewImage should upload original files and store them on the image") {
    setupOriginalFileUpload()
    val meta = newImageMeta.copy(originalFiles = Some(Seq(NewOriginalImageFileDTO(Some("  Uten tekst  ")))))

    val result = writeService.storeNewImage(meta, fileMock1, Seq(originalFileMock), userWithWriteScope).failIfFailure

    result.originalFiles.size should be(1)
    val original = result.originalFiles.head
    original.bucketKey should be("originals/randomstring.jpg")
    original.fileName should be("uten-tekst.jpg")
    original.size should be(TestData.ndlaLogoImageStream.contentLength)
    original.contentType should be(ImageContentType.Jpeg)
    original.dimensions should be(Some(domain.ImageDimensions(189, 60)))
    original.note should be(Some("Uten tekst"))
    original.uploadedBy should be(userId)
    original.uploaded should be(originalsDate)
    result.editorNotes.map(_.note) should contain("Added original file 'uten-tekst.jpg'.")
    verify(imageStorage, times(1)).uploadFromStream(
      eqTo("originals/randomstring.jpg"),
      any,
      any,
      eqTo(ImageContentType.Jpeg),
    )
  }

  test("storeNewImage should not upload anything if the original file notes do not match the files") {
    setupOriginalFileUpload()
    val meta = newImageMeta.copy(originalFiles =
      Some(Seq(NewOriginalImageFileDTO(None), NewOriginalImageFileDTO(Some("too many"))))
    )

    val result = writeService.storeNewImage(meta, fileMock1, Seq(originalFileMock), userWithWriteScope)

    result.failed.get shouldBe a[ValidationException]
    verify(imageStorage, never).uploadFromStream(any, any, any, any)
  }

  test("storeNewImage should not upload anything if an original file is invalid") {
    setupOriginalFileUpload()
    when(validationService.validateNewOriginalFile(any, any)).thenReturn(
      Seq(ValidationMessage("originalFiles", "Invalid file"))
    )

    val result = writeService.storeNewImage(newImageMeta, fileMock1, Seq(originalFileMock), userWithWriteScope)

    result.failed.get shouldBe a[ValidationException]
    verify(imageStorage, never).uploadFromStream(any, any, any, any)
  }

  test("storeNewImage should delete uploaded original files if inserting into the database fails") {
    setupOriginalFileUpload()
    NullSafeMockito
      .doReturn(Failure(new RuntimeException))
      .when(imageRepository)
      .insert(any[ImageMetaInformation])(using any[DBSession])

    writeService.storeNewImage(newImageMeta, fileMock1, Seq(originalFileMock), userWithWriteScope).isFailure should
      be(true)

    verify(imageStorage, times(1)).deleteObjects(eqTo(Seq("originals/randomstring.jpg")))
  }

  test("copyImage should not copy original files") {
    setupOriginalFileUpload()
    val existing = TestData.elg.copy(originalFiles = Seq(existingOriginalFile("keep.jpg", None)))
    when(imageRepository.withId(1L)).thenReturn(Success(Some(existing)))

    val copied = writeService.copyImage(1L, fileMock1, userWithWriteScope).failIfFailure

    copied.originalFiles should be(Seq.empty)
  }

  test("updateImageAndFile should keep, remove, re-describe and add original files") {
    setupOriginalFileUpload()
    val keep     = existingOriginalFile("keep.jpg", Some("old note"))
    val remove   = existingOriginalFile("remove.jpg", None)
    val existing = TestData.elg.copy(originalFiles = Seq(keep, remove))
    when(imageRepository.withId(1L)).thenReturn(Success(Some(existing)))
    val upd = UpdateImageMetaInformationDTO(
      language = "nb",
      title = None,
      alttext = Missing,
      copyright = None,
      tags = None,
      caption = None,
      modelReleased = None,
      inactive = None,
      aiGenerated = None,
      originalFiles = Some(Seq(UpdateOriginalImageFileDTO(keep.id, Some("new note")))),
      newOriginalFiles = Some(Seq(NewOriginalImageFileDTO(None))),
    )

    val result = writeService.updateImageAndFile(1L, upd, None, Seq(originalFileMock), userWithWriteScope).failIfFailure

    result.originalFiles.map(_.bucketKey) should be(Seq("originals/keep.jpg", "originals/randomstring.jpg"))
    result.originalFiles.head.note should be(Some("new note"))
    result.editorNotes.map(_.note) should contain allOf (
      "Removed original file 'remove.jpg'.",
      "Updated note on original file 'keep.jpg'.",
      "Added original file 'uten-tekst.jpg'.",
    )
    verify(imageStorage, times(1)).deleteObjects(eqTo(Seq("originals/remove.jpg")))
  }

  test("updateImageAndFile should keep all original files if no list of files to keep is given") {
    setupOriginalFileUpload()
    val existing = TestData.elg.copy(originalFiles = Seq(existingOriginalFile("keep.jpg", Some("note"))))
    when(imageRepository.withId(1L)).thenReturn(Success(Some(existing)))
    val upd = UpdateImageMetaInformationDTO(
      language = "nb",
      title = Some("New title"),
      alttext = Missing,
      copyright = None,
      tags = None,
      caption = None,
      modelReleased = None,
      inactive = None,
      aiGenerated = None,
      originalFiles = None,
      newOriginalFiles = None,
    )

    val result = writeService.updateImageAndFile(1L, upd, None, Seq.empty, userWithWriteScope).failIfFailure

    result.originalFiles should be(existing.originalFiles)
    verify(imageStorage, never).deleteObjects(any)
  }

  test("updateImageAndFile should fail without uploading if an unknown original file is kept") {
    setupOriginalFileUpload()
    when(imageRepository.withId(1L)).thenReturn(Success(Some(TestData.elg)))
    val upd = UpdateImageMetaInformationDTO(
      language = "nb",
      title = None,
      alttext = Missing,
      copyright = None,
      tags = None,
      caption = None,
      modelReleased = None,
      inactive = None,
      aiGenerated = None,
      originalFiles = Some(Seq(UpdateOriginalImageFileDTO(UUID.randomUUID().nn, None))),
      newOriginalFiles = None,
    )

    val result = writeService.updateImageAndFile(1L, upd, None, Seq(originalFileMock), userWithWriteScope)

    result.failed.get shouldBe a[ValidationException]
    verify(imageStorage, never).uploadFromStream(any, any, any, any)
    verify(imageRepository, never).update(any, any)(using any)
  }

  test("updateImageAndFile should delete new original files and keep removed ones if the update fails") {
    setupOriginalFileUpload()
    val remove   = existingOriginalFile("remove.jpg", None)
    val existing = TestData.elg.copy(originalFiles = Seq(remove))
    when(imageRepository.withId(1L)).thenReturn(Success(Some(existing)))
    when(imageRepository.update(any[ImageMetaInformation], any[Long])(using any[DBSession])).thenReturn(
      Failure(new RuntimeException)
    )
    val upd = UpdateImageMetaInformationDTO(
      language = "nb",
      title = None,
      alttext = Missing,
      copyright = None,
      tags = None,
      caption = None,
      modelReleased = None,
      inactive = None,
      aiGenerated = None,
      originalFiles = Some(Seq.empty),
      newOriginalFiles = None,
    )

    writeService.updateImageAndFile(1L, upd, None, Seq(originalFileMock), userWithWriteScope).isFailure should be(true)

    verify(imageStorage, times(1)).deleteObjects(eqTo(Seq("originals/randomstring.jpg")))
    verify(imageStorage, never).deleteObjects(eqTo(Seq("originals/remove.jpg")))
  }

  test("deleteImageAndFiles should delete original files") {
    setupOriginalFileUpload()
    val original = existingOriginalFile("original.jpg", None)
    when(imageRepository.withId(1L)).thenReturn(Success(Some(TestData.elg.copy(originalFiles = Seq(original)))))
    when(imageRepository.delete(eqTo(1L))(using any[DBSession])).thenReturn(Success(1))
    when(imageIndexService.deleteDocument(any[Long])).thenAnswer(i => Success(i.nn.getArgument[Long](0)))
    when(tagIndexService.deleteDocument(any[Long])).thenAnswer(i => Success(i.nn.getArgument[Long](0)))

    writeService.deleteImageAndFiles(1L).isSuccess should be(true)

    verify(imageStorage, times(1)).deleteObjects(eqTo(Seq("originals/original.jpg")))
  }
}
