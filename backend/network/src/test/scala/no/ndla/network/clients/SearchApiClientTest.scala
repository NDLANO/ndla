/*
 * Part of NDLA network
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.network.clients

import no.ndla.network.model.NdlaRequest
import no.ndla.network.tapir.auth.TokenUser
import no.ndla.network.{NdlaClient, UnitSuite}
import no.ndla.testbase.NullSafeMockito
import no.ndla.testbase.NullSafeMockito.{any, verify, when}
import org.mockito.ArgumentCaptor

import scala.util.Failure

class SearchApiClientTest extends UnitSuite {

  test("That publishedWhereUsed only searches for embeds pointing to articles") {
    given ndlaClient: NdlaClient = mock[NdlaClient]
    when(ndlaClient.fetchWithForwardedAuth[Any](any, any)(using any)).thenReturn(Failure(new RuntimeException("stop")))

    new SearchApiClient("http://search-api").publishedWhereUsed(42761L, TokenUser.SystemUser): Unit

    val captor = ArgumentCaptor.forClass(classOf[NdlaRequest]).nn
    verify(ndlaClient).fetchWithForwardedAuth[Any](NullSafeMockito.capture(captor), any)(using any)
    val params = captor.getValue.nn.uri.params
    params.get("embed-id") should be(Some("article:42761"))
    params.get("embed-resource") should be(Some("content-link,related-content"))
  }
}
