/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith.adapters

import cats.implicits.*
import io.circe.syntax.*
import no.ndla.common.CorrelationID
import no.ndla.common.auth.Permission
import no.ndla.network.model.{HttpRequestException, NdlaHttpRequest, RequestInfo}
import no.ndla.network.tapir.auth.TokenUser
import no.ndla.network.tapir.{AllErrors, ErrorHandling, ErrorHelpers, NoNullJsonPrinter}
import no.ndla.network.{ApplicationUrl, TaxonomyData}
import org.slf4j.MDC
import sttp.client4.Response
import sttp.model.{Method, RequestMetadata, StatusCode, Uri}

import scala.util.control.NonFatal
import scala.util.{Failure, Success, Try}

/** Runs another application's code in this JVM as if it handled an HTTP request from this one.
  *
  * The code runs with the request context such a request would have had (the caller's correlation id, the default
  * taxonomy version, an application url for the target), and a failure becomes the [[HttpRequestException]] the
  * target's error handling would have answered with. That way an in-process client returns exactly what its HTTP
  * counterpart does, including the failures callers inspect (`is404`, `is409`, error bodies).
  *
  * @param host
  *   The host the HTTP client would have called, used for the application url and in error messages.
  */
class InProcessTarget(host: => String, errorHandling: => ErrorHandling, errorHelpers: => ErrorHelpers) {

  /** Runs `logic` as the endpoint `method path` would. `path` is the request path, including any query string. */
  def call[T](method: Method, path: String)(logic: => Either[AllErrors, T]): Try[T] = withRequestContext(path) {
    val result =
      try logic
      catch {
        case NonFatal(ex) => errorHandling.returnError(ex).asLeft
      }
    result match {
      case Right(value) => Success(value)
      case Left(error)  => Failure(httpFailure(method, path, error))
    }
  }

  /** Like [[call]], for endpoint logic that returns a [[Try]], which the endpoint maps through its error handling. */
  def callTry[T](method: Method, path: String)(logic: => Try[T]): Try[T] = call(method, path)(fromTry(logic))

  /** Maps a failure through the target's error handling, as an endpoint returning a [[Try]] does. */
  def fromTry[T](result: Try[T]): Either[AllErrors, T] = result match {
    case Success(value) => value.asRight
    case Failure(ex)    => errorHandling.returnError(ex).asLeft
  }

  /** What `requirePermission(permissions)` on an endpoint does with the user the HTTP client would have forwarded. */
  def requirePermission(user: TokenUser, permissions: Permission*): Either[AllErrors, TokenUser] = {
    if (user.originalToken.isEmpty) errorHelpers.unauthorized.asLeft
    else if (user.hasPermissions(permissions)) user.asRight
    else errorHelpers.forbidden.asLeft
  }

  private def httpFailure(method: Method, path: String, error: AllErrors): HttpRequestException = {
    val body     = NoNullJsonPrinter.jsonPrinter.print(error.asJson)
    val uri      = Uri.parse(s"http://$host$path").getOrElse(Uri.unsafeParse(s"http://$host${path.takeWhile(_ != '?')}"))
    val response = Response(body, StatusCode(error.statusCode), RequestMetadata(method, uri, Nil))
    HttpRequestException(
      s"Received error ${response.code} ${response.statusText} when calling $uri. Body was ${response.body}",
      response,
    )
  }

  private def withRequestContext[T](path: String)(f: => T): T = {
    val callerInfo = RequestInfo.fromThreadContext()
    val callerMdc  = Option(MDC.getCopyOfContextMap)
    val request    = NdlaHttpRequest(
      serverPort = 80,
      getScheme = "http",
      getHeaderFunc = _ => None,
      serverName = host.takeWhile(_ != ':'),
      servletPath = path.takeWhile(_ != '?'),
    )

    RequestInfo(callerInfo.correlationId, TaxonomyData.defaultVersion, Some(ApplicationUrl.fromRequest(request)))
      .setThreadContextRequestInfo()
    try
      f
    finally {
      callerInfo.correlationId match {
        case Some(id) => CorrelationID.set(Some(id))
        case None     => CorrelationID.clear()
      }
      TaxonomyData.set(callerInfo.taxonomyVersion)
      callerInfo.applicationUrl match {
        case Some(url) => ApplicationUrl.set(url)
        case None      => ApplicationUrl.clear()
      }
      callerMdc match {
        case Some(mdc) => MDC.setContextMap(mdc)
        case None      => MDC.clear()
      }
    }
  }
}
