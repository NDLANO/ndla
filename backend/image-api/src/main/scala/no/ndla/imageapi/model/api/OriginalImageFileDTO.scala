/*
 * Part of NDLA image-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.imageapi.model.api

import io.circe.generic.semiauto.{deriveDecoder, deriveEncoder}
import io.circe.{Decoder, Encoder}
import no.ndla.common.model.NDLADate
import no.ndla.imageapi.model.domain.ImageContentType
import sttp.tapir.Schema.annotations.description

import java.util.UUID

@description(
  "An original version of the image file, e.g. without burnt-in text or AI markings. Only visible to editors"
)
case class OriginalImageFileDTO(
    @description("The id of the original file")
    id: UUID,
    @description("The name of the file when it was uploaded")
    fileName: String,
    @description("The size of the file in bytes")
    size: Long,
    @description("The mimetype of the file")
    contentType: ImageContentType,
    @description("Dimensions of the file, if they could be read")
    dimensions: Option[ImageDimensionsDTO],
    @description("Editorial note about the file")
    note: Option[String],
    @description("Who uploaded the file")
    uploadedBy: String,
    @description("When the file was uploaded")
    uploaded: NDLADate,
    @description("The url where editors can fetch the file. Requires authorization")
    url: String,
)

object OriginalImageFileDTO {
  implicit val encoder: Encoder[OriginalImageFileDTO] = deriveEncoder
  implicit val decoder: Decoder[OriginalImageFileDTO] = deriveDecoder
}
