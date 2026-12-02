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
import no.ndla.common.model.api.learningpath.{LearningPathStatsDTO, LearningPathV2DTO}
import no.ndla.myndlaapi.Props
import no.ndla.network.NdlaClient
import sttp.client4.{UriContext, quickRequest}

import scala.concurrent.duration.DurationInt
import scala.util.Try

class LearningPathApiClient(using ndlaClient: NdlaClient, props: Props) extends StrictLogging {
  private val learningPathTimeout = 20.seconds

  def getStats: Try[LearningPathStatsDTO] = get[LearningPathStatsDTO](s"${props.LearningpathApiUrl}/intern/stats")

  def getMyLearningpaths(feideToken: String): Try[List[LearningPathV2DTO]] = {
    val url     = s"${props.LearningpathApiUrl}/learningpath-api/v2/learningpaths/mine"
    val request = quickRequest.get(uri"$url").readTimeout(learningPathTimeout)
    ndlaClient.fetchWithForwardedFeideAuth[List[LearningPathV2DTO]](request, Some(feideToken))
  }

  private def get[A: Decoder](url: String, params: (String, String)*): Try[A] = {
    val request = quickRequest.get(uri"$url".withParams(params*)).readTimeout(learningPathTimeout)
    ndlaClient.fetchWithForwardedAuth[A](request, None)
  }
}
