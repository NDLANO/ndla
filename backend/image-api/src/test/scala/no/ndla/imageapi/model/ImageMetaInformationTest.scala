/*
 * Part of NDLA image-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.imageapi.model

import io.circe.syntax.*
import no.ndla.common.CirceUtil
import no.ndla.imageapi.model.domain.{ImageContentType, ImageMetaInformation, OriginalImageFile}
import no.ndla.imageapi.{TestEnvironment, UnitSuite}

import java.util.UUID

class ImageMetaInformationTest extends UnitSuite, TestEnvironment {
  test("that ImageMetaInformation without originalFiles decodes with no original files") {
    val json = TestData.elg.asJson.mapObject(_.remove("originalFiles")).noSpaces

    val decoded = CirceUtil.tryParseAs[ImageMetaInformation](json).failIfFailure

    decoded should be(TestData.elg.copy(originalFiles = Seq.empty))
  }

  test("that ImageMetaInformation with originalFiles survives a round trip") {
    val original = OriginalImageFile(
      id = UUID.randomUUID().nn,
      bucketKey = "originals/abc.jpg",
      fileName = "uten-tekst.jpg",
      size = 100,
      contentType = ImageContentType.Jpeg,
      dimensions = None,
      note = Some("Uten tekst"),
      uploadedBy = "ndla124",
      uploaded = TestData.updated(),
    )
    val image = TestData.elg.copy(originalFiles = Seq(original))

    CirceUtil.tryParseAs[ImageMetaInformation](CirceUtil.toJsonString(image)).failIfFailure should be(image)
  }
}
