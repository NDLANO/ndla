/*
 * Part of NDLA search-api
 * Copyright (C) 2017 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.searchapi.integration

import io.circe.Decoder
import no.ndla.common.model.domain.learningpath.LearningPath
import no.ndla.common.model.domain.learningpath.LearningPathStatus.DELETED
import no.ndla.common.model.domain.learningpath.VerificationStatus.CREATED_BY_NDLA
import no.ndla.network.NdlaClient
import no.ndla.searchapi.Props
import no.ndla.searchapi.model.domain.DomainDumpResults

import scala.util.Try

trait LearningPathApiClient extends SearchApiClient[LearningPath] {
  override val name = "learningpaths"

  override protected def getChunk(page: Int, pageSize: Int)(implicit
      d: Decoder[LearningPath]
  ): Try[DomainDumpResults[LearningPath]] = super
    .getChunk(page, pageSize)
    .map(result =>
      result.copy(results =
        result.results.filter(r => DELETED != r.status).filter(_.verificationStatus == CREATED_BY_NDLA)
      )
    )
}

class HttpLearningPathApiClient(val baseUrl: String)(using props: Props, ndlaClient: NdlaClient)
    extends LearningPathApiClient,
      HttpSearchApiClient[LearningPath] {
  override def dumpDomainPath: String                     = "intern/dump/learningpath"
  override protected def chunkParams: Map[String, String] = Map("only-published" -> "false")
}
