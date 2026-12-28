/*
 * Part of NDLA image-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.imageapi.model.domain

import io.circe.generic.semiauto.{deriveDecoder, deriveEncoder}
import io.circe.{Decoder, Encoder}
import no.ndla.common.model.NDLADate
import no.ndla.common.model.domain.UploadedFile

import java.util.UUID

case class OriginalImageFile(
    id: UUID,
    bucketKey: String,
    fileName: String,
    size: Long,
    contentType: ImageContentType,
    dimensions: Option[ImageDimensions],
    note: Option[String],
    uploadedBy: String,
    uploaded: NDLADate,
)

object OriginalImageFile {
  val BucketPrefix: String = "originals/"

  def isOriginalFileKey(bucketKey: String): Boolean = bucketKey.stripPrefix("/").startsWith(BucketPrefix)

  implicit val encoder: Encoder[OriginalImageFile] = deriveEncoder
  implicit val decoder: Decoder[OriginalImageFile] = deriveDecoder
}

case class NewOriginalImageFile(file: UploadedFile, note: Option[String])
