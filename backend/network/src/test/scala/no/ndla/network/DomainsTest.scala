/*
 * Part of NDLA network
 * Copyright (C) 2016 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.network

class DomainsTest extends UnitSuite {

  test("That local env returns the local api") {
    Domains.get("local") should equal("https://api.local.ndla.no")
  }

  test("That prod env returns prod") {
    Domains.get("prod") should equal("https://api.ndla.no")
  }

  test("That ant other env returns any other env") {
    Domains.get("anyotherenv") should equal("https://api.anyotherenv.ndla.no")
  }
}
