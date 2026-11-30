/*
 * Part of NDLA myndla-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.myndlaapi.integration.nodebb

import no.ndla.myndlaapi.TestEnvironment
import no.ndla.scalatestsuite.UnitTestSuite

import scala.util.Success

class NodeBBClientTest extends UnitTestSuite with TestEnvironment {
  test("That a logged in nodebb user gives the user id") {
    NodeBBClient.userIdFromConfigResponse(200, """{"uid":42,"csrf_token":"abc"}""") should be(Success(Some(42L)))
  }

  test("That a guest response from nodebb gives no user id") {
    NodeBBClient.userIdFromConfigResponse(200, """{"uid":0,"csrf_token":"abc"}""") should be(Success(None))
  }

  test("That a forbidden response from nodebb gives no user id") {
    NodeBBClient.userIdFromConfigResponse(403, "") should be(Success(None))
  }

  test("That an unparseable response from nodebb fails") {
    NodeBBClient.userIdFromConfigResponse(500, "<html>oops</html>").isFailure should be(true)
  }
}
