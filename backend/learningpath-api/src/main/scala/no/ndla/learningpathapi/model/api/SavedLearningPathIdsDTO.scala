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

@description("Which of the requested learningpaths the authenticated user has saved")
case class SavedLearningPathIdsDTO(
    @description("Ids of the requested learningpaths that the authenticated user has saved")
    savedIds: Seq[Long]
)

object SavedLearningPathIdsDTO {
  implicit val encoder: Encoder[SavedLearningPathIdsDTO] = deriveEncoder
  implicit val decoder: Decoder[SavedLearningPathIdsDTO] = deriveDecoder
}
