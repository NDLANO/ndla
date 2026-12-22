/*
 * Part of NDLA search
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.search

import com.sksamuel.elastic4s.{ElasticError, RequestFailure}
import no.ndla.testbase.UnitTestSuiteBase

class NdlaSearchExceptionTest extends UnitTestSuiteBase {
  private def failedWith(status: Int, errorType: String, reason: String): NdlaSearchException[String] = {
    val cause = ElasticError(errorType, reason, None, None, None, Seq.empty, None)
    val error = ElasticError(errorType, reason, None, None, None, Seq(cause), None)
    NdlaSearchException("SearchScrollRequest(1m,Some(1m))", RequestFailure(status, None, Map.empty, error))
  }

  test("That a missing search context is an invalid search context") {
    failedWith(404, "search_context_missing_exception", "No search context found for id [1]")
      .isInvalidSearchContext should be(true)
  }

  test("That a scroll id that can't be parsed is an invalid search context") {
    failedWith(400, "illegal_argument_exception", "Cannot parse scroll id").isInvalidSearchContext should be(true)
  }

  test("That a scroll rejected for the anonymous user is an invalid search context") {
    failedWith(401, "security_exception", "action [indices:data/read/scroll] requires authentication")
      .isInvalidSearchContext should be(true)
  }

  test("That other security exceptions are not an invalid search context") {
    failedWith(401, "security_exception", "action [indices:data/read/search] requires authentication")
      .isInvalidSearchContext should be(false)
  }

  test("That an exception without a request failure is not an invalid search context") {
    NdlaSearchException[String]("Failed", new RuntimeException("Failed")).isInvalidSearchContext should be(false)
  }
}
