/*
 * Part of NDLA image-api
 * Copyright (C) 2024 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.imageapi.controller

import no.ndla.common.Clock
import no.ndla.common.model.domain.UploadedFile
import no.ndla.imageapi.model.domain.{ImageContentType, OriginalImageFile}
import no.ndla.imageapi.service.ConverterService
import no.ndla.imageapi.{TestEnvironment, UnitSuite}
import no.ndla.network.tapir.{ErrorHandling, ErrorHelpers, NdlaServer, TapirController}
import no.ndla.tapirtesting.{NdlaAuthTestTokens, TapirControllerTest}
import no.ndla.testbase.NullSafeMockito
import no.ndla.testbase.NullSafeMockito.{any, eqTo, never, reset, times, verify, when}
import org.mockito.ArgumentCaptor
import sttp.client4.quick.*

import java.io.ByteArrayInputStream
import java.util.UUID
import javax.imageio.ImageIO
import scala.util.Success

class ImageControllerV3Test extends UnitSuite with TestEnvironment with TapirControllerTest {
  override implicit lazy val clock: Clock                       = mock[Clock]
  override implicit lazy val errorHelpers: ErrorHelpers         = new ErrorHelpers
  override implicit lazy val errorHandling: ErrorHandling       = new ControllerErrorHandling
  override implicit lazy val converterService: ConverterService = new ConverterService
  val controller: ImageControllerV3                             = new ImageControllerV3
  override implicit lazy val services: List[TapirController]    = List(controller)
  override implicit lazy val ndlaServer: NdlaServer             = new NdlaServer

  val authHeaderWithWriteRole   = s"Bearer ${NdlaAuthTestTokens.ImageWrite}"
  val authHeaderWithoutAnyRoles = s"Bearer ${NdlaAuthTestTokens.NoPermissions}"

  val fileBody: Array[Byte] = Array[Byte](-1, -40, -1)
  val newImageMeta: String  = """
      |{
      |  "title": "test1",
      |  "alttext": "test2",
      |  "copyright": {
      |    "license": { "license": "CC-BY-SA-4.0" },
      |    "processed": false,
      |    "creators": [],
      |    "rightsholders": [],
      |    "processors": []
      |  },
      |  "tags": [],
      |  "caption": "caption",
      |  "language": "nb",
      |  "originalFiles": [{ "note": "Uten tekst" }, {}]
      |}
    """.stripMargin
  val updateImageMeta: String = """{ "language": "nb", "newOriginalFiles": [{ "note": "Uten tekst" }] }"""

  val originalFileId: UUID            = UUID.fromString("6f1d1a52-5b4e-4f0f-9e6c-1d2f3a4b5c6d").nn
  val originalFile: OriginalImageFile = OriginalImageFile(
    id = originalFileId,
    bucketKey = "originals/abc.jpg",
    fileName = "uten-tekst.jpg",
    size = 100,
    contentType = ImageContentType.Jpeg,
    dimensions = None,
    note = None,
    uploadedBy = "ndla124",
    uploaded = TestData.updated(),
  )

  override def beforeEach(): Unit = {
    reset(clock, writeService, imageRepository, imageStorage)
    when(clock.now()).thenCallRealMethod()
    when(imageRepository.withId(1L)).thenReturn(Success(Some(TestData.elg.copy(originalFiles = Seq(originalFile)))))
  }

  private def uploadedFilesCaptor: ArgumentCaptor[Seq[UploadedFile]] = ArgumentCaptor
    .forClass(classOf[Seq[UploadedFile]])
    .asInstanceOf[ArgumentCaptor[Seq[UploadedFile]]]

  test("That POST / passes original files on to be stored with the image") {
    when(writeService.storeNewImage(any, any, any, any)).thenReturn(Success(TestData.elg))
    val captor = uploadedFilesCaptor

    val res = quickRequest
      .post(uri"http://localhost:$serverPort/image-api/v3/images")
      .multipartBody(
        multipart("metadata", newImageMeta),
        multipart("file", fileBody).fileName("image.jpg"),
        multipart("originalFiles", fileBody).fileName("original1.jpg"),
        multipart("originalFiles", fileBody).fileName("original2.jpg"),
      )
      .header("Authorization", authHeaderWithWriteRole)
      .send()

    res.code.code should be(200)
    verify(writeService, times(1)).storeNewImage(any, any, NullSafeMockito.capture(captor), any)
    captor.getValue.nn.flatMap(_.fileName) should be(Seq("original1.jpg", "original2.jpg"))
  }

  test("That POST / works without original files") {
    when(writeService.storeNewImage(any, any, any, any)).thenReturn(Success(TestData.elg))
    val captor = uploadedFilesCaptor

    val res = quickRequest
      .post(uri"http://localhost:$serverPort/image-api/v3/images")
      .multipartBody(multipart("metadata", newImageMeta), multipart("file", fileBody).fileName("image.jpg"))
      .header("Authorization", authHeaderWithWriteRole)
      .send()

    res.code.code should be(200)
    verify(writeService, times(1)).storeNewImage(any, any, NullSafeMockito.capture(captor), any)
    captor.getValue.nn should be(Seq.empty)
  }

  test("That PATCH /<id> passes new original files on to the update") {
    when(writeService.updateImageV3(any, any, any, any, any)).thenReturn(
      converterService.asApiImageMetaInformationV3(TestData.elg, Some("nb"), None)
    )
    val captor = uploadedFilesCaptor

    val res = quickRequest
      .patch(uri"http://localhost:$serverPort/image-api/v3/images/1")
      .multipartBody(
        multipart("metadata", updateImageMeta),
        multipart("originalFiles", fileBody).fileName("original.jpg"),
      )
      .header("Authorization", authHeaderWithWriteRole)
      .send()

    res.code.code should be(200)
    verify(writeService, times(1)).updateImageV3(eqTo(1L), any, eqTo(None), NullSafeMockito.capture(captor), any)
    captor.getValue.nn.flatMap(_.fileName) should be(Seq("original.jpg"))
  }

  test("That GET /<id>/originals/<file_id> requires write access") {
    val noAuth = quickRequest
      .get(uri"http://localhost:$serverPort/image-api/v3/images/1/originals/$originalFileId")
      .send()
    val noRoles = quickRequest
      .get(uri"http://localhost:$serverPort/image-api/v3/images/1/originals/$originalFileId")
      .header("Authorization", authHeaderWithoutAnyRoles)
      .send()

    noAuth.code.code should be(401)
    noRoles.code.code should be(403)
    verify(imageStorage, never).getRaw(any)
  }

  test("That GET /<id>/originals/<file_id> returns the original file without caching it publicly") {
    when(imageStorage.getRaw(eqTo("originals/abc.jpg"))).thenReturn(Success(TestData.ndlaLogoImageS3Object))

    val res = basicRequest
      .response(asByteArrayAlways)
      .get(uri"http://localhost:$serverPort/image-api/v3/images/1/originals/$originalFileId")
      .header("Authorization", authHeaderWithWriteRole)
      .send()

    res.code.code should be(200)
    res.header("Content-Type") should be(Some("image/jpeg"))
    res.header("Cache-Control") should be(Some("private, no-store"))
    val image = ImageIO.read(new ByteArrayInputStream(res.body)).nn
    image.getWidth should be(189)
  }

  test("That GET /<id>/originals/<file_id>?width= returns a scaled down file") {
    when(imageStorage.get(eqTo("originals/abc.jpg"))).thenReturn(Success(TestData.ndlaLogoImageStream))

    val res = basicRequest
      .response(asByteArrayAlways)
      .get(uri"http://localhost:$serverPort/image-api/v3/images/1/originals/$originalFileId?width=100")
      .header("Authorization", authHeaderWithWriteRole)
      .send()

    res.code.code should be(200)
    val image = ImageIO.read(new ByteArrayInputStream(res.body)).nn
    image.getWidth should be(100)
  }

  test("That GET /<id>/originals/<file_id> returns 404 for a file that does not belong to the image") {
    val res = quickRequest
      .get(uri"http://localhost:$serverPort/image-api/v3/images/1/originals/${UUID.randomUUID()}")
      .header("Authorization", authHeaderWithWriteRole)
      .send()

    res.code.code should be(404)
    verify(imageStorage, never).getRaw(any)
  }
}
