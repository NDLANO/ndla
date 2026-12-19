/*
 * Part of NDLA myndla-api
 * Copyright (C) 2025 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.myndlaapi.integration

import com.typesafe.scalalogging.StrictLogging
import io.circe.Decoder
import no.ndla.common.model.api.learningpath.{LearningPathStatsDTO, LearningPathV2DTO, MyLearningPathsResultDTO}
import no.ndla.myndlaapi.Props
import no.ndla.network.NdlaClient
import sttp.client4.{UriContext, quickRequest}

import scala.annotation.tailrec
import scala.concurrent.duration.DurationInt
import scala.util.{Failure, Success, Try}

/** Client for learningpath-api. Each abstract method is one endpoint, so it can be called over HTTP or in-process. */
trait LearningPathApiClient {
  protected val myLearningpathsPageSize = 100

  /** `GET intern/stats` */
  def getStats: Try[LearningPathStatsDTO]

  /** `GET learningpath-api/v2/learningpaths/mine`, authenticated with the Feide token */
  protected def getMyLearningpathsPage(feideToken: String, page: Int): Try[MyLearningPathsResultDTO]

  def getMyLearningpaths(feideToken: String): Try[List[LearningPathV2DTO]] = {
    @tailrec
    def fetchFrom(page: Int, fetched: List[LearningPathV2DTO]): Try[List[LearningPathV2DTO]] = {
      getMyLearningpathsPage(feideToken, page) match {
        case Failure(ex)                                                            => Failure(ex)
        case Success(result) if page * myLearningpathsPageSize >= result.totalCount =>
          Success(fetched ++ result.results)
        case Success(result) => fetchFrom(page + 1, fetched ++ result.results)
      }
    }
    fetchFrom(1, List.empty)
  }
}

class HttpLearningPathApiClient(using ndlaClient: NdlaClient, props: Props)
    extends LearningPathApiClient
    with StrictLogging {
  private val learningPathTimeout = 20.seconds

  override def getStats: Try[LearningPathStatsDTO] =
    get[LearningPathStatsDTO](s"${props.LearningpathApiUrl}/intern/stats")

  override protected def getMyLearningpathsPage(feideToken: String, page: Int): Try[MyLearningPathsResultDTO] = {
    val url     = s"${props.LearningpathApiUrl}/learningpath-api/v2/learningpaths/mine"
    val params  = Map("page" -> page.toString, "page-size" -> myLearningpathsPageSize.toString)
    val request = quickRequest.get(uri"$url".withParams(params)).readTimeout(learningPathTimeout)
    ndlaClient.fetchWithForwardedFeideAuth[MyLearningPathsResultDTO](request, Some(feideToken))
  }

  private def get[A: Decoder](url: String, params: (String, String)*): Try[A] = {
    val request = quickRequest.get(uri"$url".withParams(params*)).readTimeout(learningPathTimeout)
    ndlaClient.fetchWithForwardedAuth[A](request, None)
  }
}
