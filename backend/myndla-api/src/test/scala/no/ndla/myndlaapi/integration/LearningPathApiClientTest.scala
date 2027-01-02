/*
 * Part of NDLA myndla-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.myndlaapi.integration

import no.ndla.common.model.api.learningpath.{LearningPathV2DTO, MyLearningPathsResultDTO}
import no.ndla.myndlaapi.TestEnvironment
import no.ndla.network.model.NdlaRequest
import no.ndla.scalatestsuite.UnitTestSuite
import no.ndla.testbase.NullSafeMockito
import no.ndla.testbase.NullSafeMockito.{any, eqTo, times, verify, when}
import org.mockito.ArgumentCaptor

import scala.jdk.CollectionConverters.*
import scala.util.{Failure, Success}

class LearningPathApiClientTest extends UnitTestSuite with TestEnvironment {
  val client = new HttpLearningPathApiClient

  override def beforeEach(): Unit = {
    super.beforeEach()
    resetMocks()
  }

  private def page(page: Int, totalCount: Long, results: Seq[LearningPathV2DTO]) =
    MyLearningPathsResultDTO(totalCount = totalCount, page = page, pageSize = 100, results = results)

  test("That getMyLearningpaths fetches every page of the users learningpaths") {
    val firstPage  = Seq.fill(100)(mock[LearningPathV2DTO])
    val secondPage = Seq.fill(50)(mock[LearningPathV2DTO])
    when(ndlaClient.fetchWithForwardedFeideAuth[MyLearningPathsResultDTO](any, eqTo(Some("token")))(using any))
      .thenReturn(Success(page(1, 150, firstPage)), Success(page(2, 150, secondPage)))

    client.getMyLearningpaths("token") should be(Success((firstPage ++ secondPage).toList))

    val requests = ArgumentCaptor.forClass(classOf[NdlaRequest]).nn
    verify(ndlaClient, times(2)).fetchWithForwardedFeideAuth[MyLearningPathsResultDTO](
      NullSafeMockito.capture(requests),
      any,
    )(using any)
    val params = requests
      .getAllValues
      .nn
      .asScala
      .toList
      .map(r => (r.uri.params.get("page"), r.uri.params.get("page-size")))
    params should be(List((Some("1"), Some("100")), (Some("2"), Some("100"))))
  }

  test("That getMyLearningpaths only fetches one page when the user has no learningpaths") {
    when(ndlaClient.fetchWithForwardedFeideAuth[MyLearningPathsResultDTO](any, any)(using any)).thenReturn(
      Success(page(1, 0, Seq.empty))
    )

    client.getMyLearningpaths("token") should be(Success(List.empty))
    verify(ndlaClient, times(1)).fetchWithForwardedFeideAuth[MyLearningPathsResultDTO](any, any)(using any)
  }

  test("That getMyLearningpaths fails if a page fails") {
    val exception = new RuntimeException("Nope")
    when(ndlaClient.fetchWithForwardedFeideAuth[MyLearningPathsResultDTO](any, any)(using any)).thenReturn(
      Success(page(1, 150, Seq.fill(100)(mock[LearningPathV2DTO]))),
      Failure(exception),
    )

    client.getMyLearningpaths("token") should be(Failure(exception))
  }
}
