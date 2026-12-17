/*
 * Part of NDLA image-api
 * Copyright (C) 2016 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.imageapi.service

import no.ndla.common.model.NDLADate
import no.ndla.common.model.domain.AiGenerated
import no.ndla.common.model.domain.article.Copyright
import no.ndla.imageapi.model.domain.*
import no.ndla.imageapi.{TestEnvironment, UnitSuite}
import no.ndla.common.auth.Permission.IMAGE_API_WRITE
import no.ndla.network.tapir.auth.TokenUser

import java.util.UUID
import scala.util.Success

class ConverterServiceTest extends UnitSuite with TestEnvironment {

  override lazy val converterService = new ConverterService

  val updated: NDLADate = NDLADate.of(2017, 4, 1, 12, 15, 32)

  val someDims: Some[ImageDimensions] = Some(ImageDimensions(100, 100))
  val full                            = new ImageFileData("/123.png", 200, ImageContentType.Png, someDims, Seq.empty, None, "nb")
  val wanting                         = new ImageFileData("123.png", 200, ImageContentType.Png, someDims, Seq.empty, None, "und")

  val DefaultImageMetaInformation = new ImageMetaInformation(
    id = Some(1),
    titles = List(ImageTitle("test", "nb")),
    alttexts = List(),
    images = Seq(full),
    copyright = Copyright("", None, List(), List(), List(), None, None, false),
    tags = List(),
    captions = List(),
    updatedBy = "ndla124",
    updated = updated,
    created = updated,
    createdBy = "ndla124",
    modelReleased = ModelReleasedStatus.YES,
    editorNotes = Seq.empty,
    inactive = false,
    aiGenerated = None,
    originalFiles = Seq.empty,
  )

  val WantingImageMetaInformation = new ImageMetaInformation(
    id = Some(1),
    titles = List(ImageTitle("test", "nb")),
    alttexts = List(),
    images = Seq(wanting),
    copyright = Copyright("", None, List(), List(), List(), None, None, false),
    tags = List(),
    captions = List(),
    updatedBy = "ndla124",
    updated = updated,
    created = updated,
    createdBy = "ndla124",
    modelReleased = ModelReleasedStatus.YES,
    editorNotes = Seq.empty,
    inactive = false,
    aiGenerated = Some(AiGenerated.No),
    originalFiles = Seq.empty,
  )

  val MultiLangImage = new ImageMetaInformation(
    id = Some(2),
    titles = List(ImageTitle("nynorsk", "nn"), ImageTitle("english", "en"), ImageTitle("norsk", "und")),
    alttexts = List(),
    images = Seq(full.copy(language = "nn")),
    copyright = Copyright("", None, List(), List(), List(), None, None, false),
    tags = List(),
    captions = List(),
    updatedBy = "ndla124",
    updated = updated,
    created = updated,
    createdBy = "ndla124",
    modelReleased = ModelReleasedStatus.YES,
    editorNotes = Seq.empty,
    inactive = false,
    aiGenerated = Some(AiGenerated.No),
    originalFiles = Seq.empty,
  )

  test("That asApiImageMetaInformationWithDomainUrl returns links with domain urls") {
    {
      val Success(apiImage) = converterService.asApiImageMetaInformationWithDomainUrlV2(
        DefaultImageMetaInformation,
        Some("nb"),
        None,
      ): @unchecked
      apiImage.metaUrl should equal(s"${props.ImageApiV2UrlBase}1")
      apiImage.imageUrl should equal(s"${props.RawImageUrlBase}/123.png")
    }
    {
      val Success(apiImage) = converterService.asApiImageMetaInformationWithDomainUrlV2(
        WantingImageMetaInformation,
        Some("nb"),
        None,
      ): @unchecked
      apiImage.metaUrl should equal(s"${props.ImageApiV2UrlBase}1")
      apiImage.imageUrl should equal(s"${props.RawImageUrlBase}/123.png")
    }
  }

  test("That asApiImageMetaInformationWithApplicationUrlAndSingleLanguage returns links with applicationUrl") {
    val Success(apiImage) = converterService.asApiImageMetaInformationWithApplicationUrlV2(
      DefaultImageMetaInformation,
      None,
      None,
    ): @unchecked
    apiImage.metaUrl should equal(s"${props.Domain}/image-api/v2/images/1")
    apiImage.imageUrl should equal(s"${props.Domain}/image-api/raw/123.png")
  }

  test("That asApiImageMetaInformationWithDomainUrlAndSingleLanguage returns links with domain urls") {
    val Success(apiImage) =
      converterService.asApiImageMetaInformationWithDomainUrlV2(DefaultImageMetaInformation, None, None): @unchecked
    apiImage.metaUrl should equal("http://api-gateway.ndla-local/image-api/v2/images/1")
    apiImage.imageUrl should equal("http://api-gateway.ndla-local/image-api/raw/123.png")
  }

  test(
    "That asApiImageMetaInformationWithApplicationUrlAndSingleLanguage returns links even if language is not supported"
  ) {
    val Success(apiImage) = converterService.asApiImageMetaInformationWithApplicationUrlV2(
      DefaultImageMetaInformation,
      Some("RandomLangauge"),
      None,
    ): @unchecked

    apiImage.metaUrl should equal(s"${props.Domain}/image-api/v2/images/1")
    apiImage.imageUrl should equal(s"${props.Domain}/image-api/raw/123.png")
  }

  test("That asApiImageMetaInformationWithDomainUrlAndSingleLanguage returns links even if language is not supported") {
    val Success(apiImage) = converterService.asApiImageMetaInformationWithDomainUrlV2(
      DefaultImageMetaInformation,
      Some("RandomLangauge"),
      None,
    ): @unchecked
    apiImage.metaUrl should equal("http://api-gateway.ndla-local/image-api/v2/images/1")
    apiImage.imageUrl should equal("http://api-gateway.ndla-local/image-api/raw/123.png")
  }

  test("that asImageMetaInformationV2 properly") {
    val Success(result1) =
      converterService.asImageMetaInformationV2(MultiLangImage, Some("nb"), "", None, None): @unchecked
    result1.id should be("2")
    result1.title.language should be("nn")

    val Success(result2) =
      converterService.asImageMetaInformationV2(MultiLangImage, Some("en"), "", None, None): @unchecked
    result2.id should be("2")
    result2.title.language should be("en")

    val Success(result3) =
      converterService.asImageMetaInformationV2(MultiLangImage, Some("nn"), "", None, None): @unchecked
    result3.id should be("2")
    result3.title.language should be("nn")

  }

  test("that asImageMetaInformationV2 returns sorted supportedLanguages") {
    val Success(result) =
      converterService.asImageMetaInformationV2(MultiLangImage, Some("nb"), "", None, None): @unchecked
    result.supportedLanguages should be(Seq("nn", "en", "und"))
  }

  test("that withoutLanguage removes correct language") {
    val result1 = converterService.withoutLanguage(MultiLangImage, "en", TokenUser.SystemUser)
    converterService.getSupportedLanguages(result1) should be(Seq("nn", "und"))
    val result2 = converterService.withoutLanguage(MultiLangImage, "nn", TokenUser.SystemUser)
    converterService.getSupportedLanguages(result2) should be(Seq("en", "und"))
    val result3 = converterService.withoutLanguage(MultiLangImage, "und", TokenUser.SystemUser)
    converterService.getSupportedLanguages(result3) should be(Seq("nn", "en"))
    val result4 = converterService.withoutLanguage(
      converterService.withoutLanguage(MultiLangImage, "und", TokenUser.SystemUser),
      "en",
      TokenUser.SystemUser,
    )
    converterService.getSupportedLanguages(result4) should be(Seq("nn"))
  }

  test("That with new image file returns metadata from new image") {
    val newImage = new ImageFileData(
      fileName = "somename.jpg",
      size = 123,
      contentType = ImageContentType.Jpeg,
      dimensions = Some(ImageDimensions(123, 555)),
      variants = Seq.empty,
      originalDate = None,
      language = "nb",
    )

    val result = converterService.withNewImageFile(MultiLangImage, newImage, "nb", TokenUser.SystemUser)
    result.images.find(_.language == "nb").get.size should be(123)
    result.images.find(_.language == "nb").get.dimensions should be(Some(ImageDimensions(123, 555)))
    result.images.find(_.language == "nb").get.contentType should be(ImageContentType.Jpeg)
  }

  test("That original files are only shown to editors, with a url to the editor-only endpoint") {
    val fileId   = UUID.fromString("6f1d1a52-5b4e-4f0f-9e6c-1d2f3a4b5c6d").nn
    val original = OriginalImageFile(
      id = fileId,
      bucketKey = "originals/abc.png",
      fileName = "uten-tekst.png",
      size = 300,
      contentType = ImageContentType.Png,
      dimensions = someDims,
      note = Some("Uten tekst"),
      uploadedBy = "ndla124",
      uploaded = updated,
    )
    val image  = DefaultImageMetaInformation.copy(originalFiles = Seq(original))
    val editor = TokenUser("ndla124", Set(IMAGE_API_WRITE), None)
    val reader = TokenUser("someone", Set.empty, None)

    converterService.asApiImageMetaInformationV3(image, Some("nb"), None).get.originalFiles should be(None)
    converterService.asApiImageMetaInformationV3(image, Some("nb"), Some(reader)).get.originalFiles should be(None)

    val files = converterService.asApiImageMetaInformationV3(image, Some("nb"), Some(editor)).get.originalFiles.get
    files.size should be(1)
    files.head.id should be(fileId)
    files.head.fileName should be("uten-tekst.png")
    files.head.note should be(Some("Uten tekst"))
    files.head.url should be(s"${props.ImageApiV3UrlBase}1/originals/$fileId")
  }
}
