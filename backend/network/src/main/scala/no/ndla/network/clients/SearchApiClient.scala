/*
 * Part of NDLA network
 * Copyright (C) 2025 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.network.clients

import com.typesafe.scalalogging.StrictLogging
import io.circe.{Decoder, Encoder}
import no.ndla.common.CirceUtil
import no.ndla.common.model.api.search.{MultiSearchResultDTO, MultiSearchSummaryDTO}
import no.ndla.common.model.domain.Content
import no.ndla.network.NdlaClient
import no.ndla.network.model.HttpRequestException
import no.ndla.network.tapir.auth.TokenUser
import sttp.client4.quick.*

import scala.concurrent.duration.DurationInt
import scala.concurrent.{ExecutionContext, Future}
import scala.util.{Failure, Success, Try}

/** Client for search-api. The calls to search-api's endpoints are abstract, so they can be made over HTTP or
  * in-process; what the client does with their results (retries, fallbacks) is shared.
  */
trait SearchApiClient extends StrictLogging {
  private val indexRetryCount = 3

  /** `POST intern/{name}/` */
  protected def postIndexDocument[D <: Content: {Decoder, Encoder}](
      name: String,
      document: D,
      user: Option[TokenUser],
  ): Try[D]

  /** `DELETE intern/{name}/{id}`. Failures are ignored. */
  def deleteDocument(id: Long, name: String): Long

  /** `GET search-api/v1/search/` for published content embedding the article. */
  protected def searchEmbedUsage(articleId: Long, user: TokenUser): Try[MultiSearchResultDTO]

  /** `GET search-api/v1/search/grep/replacements` */
  def convertGrepCodes(grepCodes: Seq[String], user: TokenUser): Try[Map[String, String]]

  def indexDocument[D <: Content: {Decoder, Encoder}](name: String, document: D, user: Option[TokenUser])(using
      ex: ExecutionContext
  ): D = {
    def attemptIndex(document: D, user: Option[TokenUser], attempt: Int): D = {
      val future = Future(postIndexDocument[D](name, document, user))

      val id       = document.id.getOrElse(-1L)
      val revision = document.revision.getOrElse(-1)

      future.onComplete { completed =>
        completed.flatten match {
          case Success(_) => logger.info(
              s"Successfully indexed $name with id '$id' and revision '$revision' after $attempt attempts in search-api"
            )
          case Failure(ex: HttpRequestException) if ex.is409 =>
            logger.info(s"$name with id '$id' and revision '$revision' already exists in search index. Skipping.")
          case Failure(_) if attempt < indexRetryCount => attemptIndex(document, user, attempt + 1)
          case Failure(ex)                             => logger.error(
              s"Failed to index $name with id '$id' and revision '$revision' after $attempt attempts in search-api",
              ex,
            )
        }
      }
      document
    }
    attemptIndex(document, user, 1)
  }

  def publishedWhereUsed(articleId: Long, user: TokenUser): Seq[MultiSearchSummaryDTO] = {
    searchEmbedUsage(articleId, user) match {
      case Success(value) => value
          .results
          .collect { case x: MultiSearchSummaryDTO =>
            x
          }
      case Failure(_) => Seq.empty
    }
  }
}

class HttpSearchApiClient(SearchApiBaseUrl: String)(using ndlaClient: NdlaClient) extends SearchApiClient {
  private val InternalEndpoint        = s"$SearchApiBaseUrl/intern"
  private val SearchEndpointPublished = s"$SearchApiBaseUrl/search-api/v1/search/"
  private val indexTimeout            = 60.seconds

  override protected def postIndexDocument[D <: Content: {Decoder, Encoder}](
      name: String,
      document: D,
      user: Option[TokenUser],
  ): Try[D] = {
    ndlaClient.fetchWithForwardedAuth[D](
      quickRequest
        .post(uri"$InternalEndpoint/$name/")
        .body(CirceUtil.toJsonString(document))
        .readTimeout(indexTimeout)
        .header("content-type", "application/json"),
      user,
    )
  }

  override def deleteDocument(id: Long, name: String): Long = {
    ndlaClient.doRequest(quickRequest.delete(uri"$InternalEndpoint/$name/$id").readTimeout(indexTimeout)): Unit
    id
  }

  override protected def searchEmbedUsage(articleId: Long, user: TokenUser): Try[MultiSearchResultDTO] =
    get[MultiSearchResultDTO](
      SearchEndpointPublished,
      user,
      "embed-resource" -> "content-link,related-content",
      "embed-id"       -> s"$articleId",
    )

  private def get[A: Decoder](endpointUrl: String, user: TokenUser, params: (String, String)*): Try[A] = {
    ndlaClient.fetchWithForwardedAuth[A](quickRequest.get(uri"$endpointUrl".withParams(params*)), Some(user))
  }

  override def convertGrepCodes(grepCodes: Seq[String], user: TokenUser): Try[Map[String, String]] = {
    get[Map[String, String]](s"${SearchEndpointPublished}grep/replacements", user, "codes" -> grepCodes.mkString(","))
  }
}
