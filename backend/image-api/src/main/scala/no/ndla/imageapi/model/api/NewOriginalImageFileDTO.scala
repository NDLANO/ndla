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
import sttp.tapir.Schema.annotations.description

@description("Information about a new original file. Describes the `originalFiles` file part at the same position")
case class NewOriginalImageFileDTO(
    @description("Editorial note about the file")
    note: Option[String]
)

object NewOriginalImageFileDTO {
  implicit val encoder: Encoder[NewOriginalImageFileDTO] = deriveEncoder
  implicit val decoder: Decoder[NewOriginalImageFileDTO] = deriveDecoder
}
