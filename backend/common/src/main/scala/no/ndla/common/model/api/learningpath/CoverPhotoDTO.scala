/*
 * Part of NDLA common
 * Copyright (C) 2016 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.common.model.api.learningpath

import io.circe.generic.semiauto.{deriveDecoder, deriveEncoder}
import io.circe.{Decoder, Encoder}

case class CoverPhotoDTO(url: String, metaUrl: String)

object CoverPhotoDTO {
  implicit val encoder: Encoder[CoverPhotoDTO] = deriveEncoder
  implicit val decoder: Decoder[CoverPhotoDTO] = deriveDecoder
}
