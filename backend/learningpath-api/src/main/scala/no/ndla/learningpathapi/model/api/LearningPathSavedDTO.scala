/*
 * Part of NDLA learningpath-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.learningpathapi.model.api

import io.circe.generic.semiauto.{deriveDecoder, deriveEncoder}
import io.circe.{Decoder, Encoder}
import sttp.tapir.Schema.annotations.description

@description("Whether the authenticated user has saved a learningpath")
case class LearningPathSavedDTO(
    @description("True if the authenticated user has saved the learningpath")
    isSaved: Boolean
)

object LearningPathSavedDTO {
  implicit val encoder: Encoder[LearningPathSavedDTO] = deriveEncoder
  implicit val decoder: Decoder[LearningPathSavedDTO] = deriveDecoder
}
