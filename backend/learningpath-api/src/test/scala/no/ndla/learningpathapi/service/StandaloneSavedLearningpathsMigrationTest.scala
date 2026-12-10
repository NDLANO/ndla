/*
 * Part of NDLA learningpath-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.learningpathapi.service

import no.ndla.common.model.NDLADate
import no.ndla.common.model.api.FavoritedResourceDTO
import no.ndla.common.model.domain.ResourceType
import no.ndla.learningpathapi.{UnitSuite, UnitTestEnvironment}
import no.ndla.testbase.NullSafeMockito.{any, eqTo, never, verify, when}

import scala.util.{Failure, Success}

class StandaloneSavedLearningpathsMigrationTest extends UnitSuite with UnitTestEnvironment {
  val job = new StandaloneSavedLearningpathsMigration

  private val date                                          = NDLADate.of(2026, 1, 2, 3, 4, 5)
  private def favorite(feideId: String, id: String)         = FavoritedResourceDTO(feideId, id, date)
  private def favorites(n: Int): List[FavoritedResourceDTO] = (1 to n).toList.map(i => favorite("feide-1", i.toString))

  override def beforeEach(): Unit = resetMocks()

  test("That favorited learningpaths are saved with their favorited date, and invalid ids are skipped") {
    when(myndlaApiClient.getFavoritedResources(eqTo(ResourceType.Learningpath), eqTo(1), any)).thenReturn(
      Success(List(favorite("feide-1", "1"), favorite("feide-2", "2"), favorite("feide-1", "not-a-number")))
    )
    when(learningPathRepository.saveExistingLearningPath(eqTo(1L), eqTo("feide-1"), eqTo(date))(using any)).thenReturn(
      Success(true)
    )
    when(learningPathRepository.saveExistingLearningPath(eqTo(2L), eqTo("feide-2"), eqTo(date))(using any)).thenReturn(
      Success(false)
    )

    job.execute().isSuccess should be(true)

    verify(learningPathRepository).saveExistingLearningPath(eqTo(1L), eqTo("feide-1"), eqTo(date))(using any)
    verify(learningPathRepository).saveExistingLearningPath(eqTo(2L), eqTo("feide-2"), eqTo(date))(using any)
    verify(learningPathRepository, never).saveExistingLearningPath(eqTo(0L), any, any)(using any)
    verify(myndlaApiClient, never).getFavoritedResources(any, eqTo(2), any)
  }

  test("That the next page is fetched when a page is full, until an incomplete page is returned") {
    when(myndlaApiClient.getFavoritedResources(eqTo(ResourceType.Learningpath), eqTo(1), any)).thenReturn(
      Success(favorites(500))
    )
    when(myndlaApiClient.getFavoritedResources(eqTo(ResourceType.Learningpath), eqTo(2), any)).thenReturn(
      Success(favorites(3))
    )
    when(learningPathRepository.saveExistingLearningPath(any, any, any)(using any)).thenReturn(Success(true))

    job.execute().isSuccess should be(true)

    verify(myndlaApiClient).getFavoritedResources(eqTo(ResourceType.Learningpath), eqTo(2), any)
    verify(myndlaApiClient, never).getFavoritedResources(any, eqTo(3), any)
  }

  test("That the job fails when favorites cannot be fetched") {
    when(myndlaApiClient.getFavoritedResources(any, any, any)).thenReturn(Failure(new RuntimeException("boom")))

    job.execute().isFailure should be(true)
  }
}
