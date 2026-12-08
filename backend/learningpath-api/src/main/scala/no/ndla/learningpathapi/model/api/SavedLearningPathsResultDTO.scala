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
import no.ndla.common.model.api.learningpath.LearningPathV2DTO
import sttp.tapir.Schema.annotations.description

@description("Learningpaths the user has saved")
case class SavedLearningPathsResultDTO(
    @description("The total number of saved learningpaths visible to the user")
    totalCount: Long,
    @description("The page the results are shown from")
    page: Int,
    @description("The number of results per page")
    pageSize: Int,
    @description("The saved learningpaths, most recently saved first")
    results: List[LearningPathV2DTO],
)

object SavedLearningPathsResultDTO {
  implicit val encoder: Encoder[SavedLearningPathsResultDTO] = deriveEncoder
  implicit val decoder: Decoder[SavedLearningPathsResultDTO] = deriveDecoder
}
