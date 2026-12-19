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

import java.util.UUID

@description("An existing original file to keep")
case class UpdateOriginalImageFileDTO(
    @description("The id of the original file")
    id: UUID,
    @description("Editorial note about the file")
    note: Option[String],
)

object UpdateOriginalImageFileDTO {
  implicit val encoder: Encoder[UpdateOriginalImageFileDTO] = deriveEncoder
  implicit val decoder: Decoder[UpdateOriginalImageFileDTO] = deriveDecoder
}
