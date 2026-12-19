/*
 * Part of NDLA learningpath-api
 * Copyright (C) 2018 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.learningpathapi.integration
import java.util.concurrent.Executors
import com.typesafe.scalalogging.StrictLogging
import no.ndla.common.CirceUtil
import no.ndla.common.model.domain.learningpath.LearningPath
import no.ndla.network.NdlaClient
import sttp.client4.quick.*
import no.ndla.learningpathapi.Props
import no.ndla.learningpathapi.model.domain.*
import no.ndla.network.model.NdlaRequest
import no.ndla.network.tapir.auth.TokenUser
import sttp.client4.Response

import scala.concurrent.duration.DurationInt
import scala.concurrent.{ExecutionContext, ExecutionContextExecutor, Future}
import scala.util.{Failure, Success, Try}

/** Client for search-api. Each abstract method is one endpoint, so it can be called over HTTP or in-process. */
trait SearchApiClient extends StrictLogging {

  /** `DELETE intern/learningpath/{id}` */
  def deleteLearningPathDocument(id: Long, user: Option[TokenUser]): Try[?]

  /** `POST intern/learningpath/` */
  protected def postLearningPathDocument(document: LearningPath, user: Option[TokenUser]): Try[?]

  def indexLearningPathDocument(document: LearningPath, user: Option[TokenUser]): Future[Try[?]] = {
    val idString                              = document.id.map(_.toString).getOrElse("<missing id>")
    implicit val ec: ExecutionContextExecutor = ExecutionContext.fromExecutor(Executors.newFixedThreadPool(1))
    val future                                = Future(postLearningPathDocument(document, user))

    future.onComplete {
      case Success(req) => req match {
          case Failure(ex) =>
            logger.error(s"Failed when calling search-api for indexing '$idString': '${ex.getMessage}'", ex)
          case Success(_) => logger.info(s"Successfully called search-api for indexing '$idString'")
        }
      case Failure(ex) =>
        logger.error(s"Future failed when calling search-api for indexing '$idString': '${ex.getMessage}'", ex)
    }

    future
  }
}

class HttpSearchApiClient(using ndlaClient: NdlaClient, props: Props) extends SearchApiClient {
  private val IndexTimeout = 90.seconds

  override def deleteLearningPathDocument(id: Long, user: Option[TokenUser]): Try[?] = {
    val req = quickRequest.delete(uri"http://${props.SearchApiHost}/intern/learningpath/$id").readTimeout(IndexTimeout)

    doRawRequest(req, user)
  }

  override protected def postLearningPathDocument(document: LearningPath, user: Option[TokenUser]): Try[?] = {
    val body = CirceUtil.toJsonString(document)

    val req = quickRequest
      .post(uri"http://${props.SearchApiHost}/intern/learningpath/")
      .header("Content-Type", "application/json")
      .body(body)
      .readTimeout(IndexTimeout)

    doRawRequest(req, user)
  }

  private def doRawRequest(request: NdlaRequest, user: Option[TokenUser]): Try[Response[String]] = {
    ndlaClient.fetchRawWithForwardedAuth(request, user) match {
      case Success(r) =>
        if (r.code.isSuccess) Success(r)
        else Failure(
          SearchException(s"Got status code '${r.code}' when attempting to request search-api. Body was: '${r.body}'")
        )
      case Failure(ex) => Failure(ex)

    }
  }

}
