/*
 * Part of NDLA common
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.common.model.api.learningpath

import io.circe.generic.semiauto.{deriveDecoder, deriveEncoder}
import io.circe.{Decoder, Encoder}
import sttp.tapir.Schema.annotations.description

@description("Paginated list of the learningpaths owned by the user")
case class MyLearningPathsResultDTO(
    @description("Total number of learningpaths owned by the user")
    totalCount: Long,
    @description("Current page number")
    page: Int,
    @description("Number of results per page")
    pageSize: Int,
    @description("The learningpaths on this page")
    results: Seq[LearningPathV2DTO],
)

object MyLearningPathsResultDTO {
  implicit val encoder: Encoder[MyLearningPathsResultDTO] = deriveEncoder
  implicit val decoder: Decoder[MyLearningPathsResultDTO] = deriveDecoder
}
