/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith.adapters

import no.ndla.common.configuration.BaseProps
import no.ndla.common.model.api.learningpath.{LearningPathStatsDTO, MyLearningPathsResultDTO}
import no.ndla.common.model.domain.Title
import no.ndla.draftapi.integration.{
  LearningPath as DraftLearningPath,
  LearningpathApiClient as DraftLearningpathApiClient,
}
import no.ndla.learningpathapi.ComponentRegistry
import no.ndla.learningpathapi.model.domain.MyLearningPathsSort
import no.ndla.myndlaapi.integration.LearningPathApiClient as MyndlaLearningPathApiClient
import no.ndla.network.model.CombinedUserWithMyNDLAUser
import no.ndla.network.tapir.auth.TokenUser
import sttp.model.Method

import scala.util.{Failure, Success, Try}

/** draft-api's learningpath-api client that calls learningpath-api in this JVM. */
class InProcessDraftLearningpathApiClient(learningpath: => ComponentRegistry)(using props: BaseProps)
    extends DraftLearningpathApiClient {
  private lazy val target =
    InProcessTarget(props.LearningpathApiHost, learningpath.errorHandling, learningpath.errorHelpers)

  override def getLearningpathsWithId(articleId: Long, user: TokenUser): Try[Seq[DraftLearningPath]] = target
    .callTry(Method.GET, s"/learningpath-api/v2/learningpaths/contains-article/$articleId") {
      learningpath.searchService.containsArticle(articleId)
    }
    .map(_.map(summary => DraftLearningPath(summary.id, Title(summary.title.title, summary.title.language))))
}

/** myndla-api's learningpath-api client that calls learningpath-api in this JVM. */
class InProcessMyndlaLearningPathApiClient(learningpath: => ComponentRegistry)(using props: BaseProps)
    extends MyndlaLearningPathApiClient {
  private lazy val target =
    InProcessTarget(props.LearningpathApiHost, learningpath.errorHandling, learningpath.errorHelpers)

  override def getStats: Try[LearningPathStatsDTO] = target.callTry(Method.GET, "/intern/stats") {
    val repository = learningpath.learningPathRepository
    for {
      count      <- repository.myNdlaLearningPathCount
      ownerCount <- repository.myNdlaLearningPathOwnerCount
    } yield LearningPathStatsDTO(count, ownerCount)
  }

  override protected def getMyLearningpathsPage(feideToken: String, page: Int): Try[MyLearningPathsResultDTO] = target
    .call(Method.GET, s"/learningpath-api/v2/learningpaths/mine?page=$page&page-size=$myLearningpathsPageSize") {
      learningpath.feideAuth.decodeFeideUser(feideToken) match {
        case Failure(_)         => Left(learningpath.errorHelpers.unauthorized)
        case Success(feideUser) => target.fromTry(
            learningpath
              .readService
              .withOwnerV2(
                CombinedUserWithMyNDLAUser(None, feideUser),
                learningpath.props.DefaultLanguage,
                true,
                MyLearningPathsSort.ByCreatedDesc,
                myLearningpathsPageSize,
                page,
              )
          )
      }
    }
}
