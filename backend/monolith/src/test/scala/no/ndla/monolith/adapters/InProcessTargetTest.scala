/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith.adapters

import io.circe.Json
import no.ndla.common.Clock
import no.ndla.common.auth.Permission
import no.ndla.common.auth.Permission.ARTICLE_API_WRITE
import no.ndla.common.configuration.BaseProps
import no.ndla.common.errors.{ValidationException, ValidationMessage}
import no.ndla.network.TaxonomyData
import no.ndla.network.model.{HttpRequestException, RequestInfo}
import no.ndla.network.tapir.auth.TokenUser
import no.ndla.network.tapir.{AllErrors, ErrorHandling, ErrorHelpers}
import no.ndla.scalatestsuite.UnitTestSuite
import sttp.model.Method

import scala.util.{Failure, Success, Try}

class InProcessTargetTest extends UnitTestSuite {
  given props: BaseProps = new BaseProps {
    override def ApplicationName: String          = "in-process-test"
    override def ApplicationPort: Int             = 1
    override val ndlaAuth0Scopes: Seq[Permission] = Seq.empty
  }
  given clock: Clock               = new Clock
  given errorHelpers: ErrorHelpers = new ErrorHelpers

  val errorHandling: ErrorHandling = new ErrorHandling {
    override def handleErrors: PartialFunction[Throwable, AllErrors] = {
      case _: NoSuchElementException => errorHelpers.notFound
      case ex: ValidationException   => errorHelpers.validationError(ex)
    }
  }

  val target: InProcessTarget = InProcessTarget("example-api.ndla-local", errorHandling, errorHelpers)

  private def httpFailure[T](result: Try[T]): HttpRequestException = result match {
    case Failure(ex: HttpRequestException) => ex
    case other                             => fail(s"Expected an HttpRequestException, got $other")
  }

  private def bodyField(ex: HttpRequestException, field: String): Option[Json] = io
    .circe
    .parser
    .parse(ex.httpResponse.body)
    .toOption
    .flatMap(_.hcursor.downField(field).focus)

  test("That a successful call returns its value") {
    target.callTry(Method.GET, "/example-api/v1/things/1")(Success(1)) should be(Success(1))
  }

  test("That a failure becomes the response the endpoint's error handling gives") {
    val ex =
      httpFailure(target.callTry(Method.GET, "/example-api/v1/things/1")(Failure(new NoSuchElementException("nope"))))
    ex.is404 should be(true)
    ex.httpResponse.request.method should be(Method.GET)
    ex.httpResponse.request.uri.toString should be("http://example-api.ndla-local/example-api/v1/things/1")
    bodyField(ex, "code").flatMap(_.asString) should be(Some("NOT_FOUND"))
    bodyField(ex, "statusCode") should be(None)
  }

  test("That a thrown exception is handled like a failure") {
    val ex = httpFailure(target.callTry[Int](Method.GET, "/a")(throw new NoSuchElementException("nope")))
    ex.is404 should be(true)
  }

  test("That an unhandled exception becomes a 500") {
    httpFailure(target.callTry(Method.GET, "/a")(Failure(IllegalStateException("boom")))).code should be(500)
  }

  test("That a validation failure carries the messages in its body, like the endpoint's") {
    val messages = Seq(ValidationMessage("title", "Missing"))
    val ex       = httpFailure(target.callTry(Method.POST, "/a")(Failure(ValidationException(errors = messages))))
    ex.code should be(400)
    bodyField(ex, "messages").flatMap(_.asArray).map(_.size) should be(Some(1))
  }

  test("That requirePermission answers like the endpoint's security logic") {
    def call(user: TokenUser) = target.call(Method.POST, "/a")(target.requirePermission(user, ARTICLE_API_WRITE))

    httpFailure(call(TokenUser("user", Set(ARTICLE_API_WRITE), None))).code should be(401)
    httpFailure(call(TokenUser("user", Set.empty, Some("token")))).code should be(403)
    call(TokenUser("user", Set(ARTICLE_API_WRITE), Some("token"))).isSuccess should be(true)
  }

  test("That the target sees a fresh request context and the caller's is restored afterwards") {
    val callerInfo = RequestInfo(Some("correlation-id"), "some-taxonomy-version", Some("http://caller/caller-path/"))
    callerInfo.setThreadContextRequestInfo()

    val seen =
      target.callTry(Method.GET, "/example-api/v1/things/1?language=nb")(Success(RequestInfo.fromThreadContext()))

    seen.map(_.correlationId) should be(Success(Some("correlation-id")))
    seen.map(_.taxonomyVersion) should be(Success(TaxonomyData.defaultVersion))
    seen.toOption.flatMap(_.applicationUrl).exists(_.endsWith("/example-api/v1/things/1/")) should be(true)
    RequestInfo.fromThreadContext() should be(callerInfo)
    RequestInfo.clear()
  }

  test("That a caller without request context is left without one") {
    RequestInfo.clear()
    target.callTry(Method.GET, "/a")(Success(())).isSuccess should be(true)
    RequestInfo.fromThreadContext() should be(RequestInfo(None, TaxonomyData.defaultVersion, None))
  }
}
