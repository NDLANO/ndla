/*
 * Part of NDLA image-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.imageapi.service.search

import no.ndla.imageapi.model.ImageConversionException
import no.ndla.imageapi.model.domain.SearchResult
import no.ndla.imageapi.service.ConverterService
import no.ndla.imageapi.{TestEnvironment, UnitSuite}

import scala.util.{Failure, Success}

class SearchConverterServiceTest extends UnitSuite with TestEnvironment {
  override implicit lazy val converterService: ConverterService             = new ConverterService
  override implicit lazy val searchConverterService: SearchConverterService = new SearchConverterService

  private val validImage  = searchConverterService.asSearchableImage(TestData.bjorn)
  private val brokenImage =
    searchConverterService.asSearchableImage(TestData.bjorn.copy(id = Some(3), images = Seq.empty))

  test("asApiSearchResultV3 skips images that cannot be converted") {
    val searchResult = SearchResult(
      totalCount = 2,
      page = Some(1),
      pageSize = 10,
      language = "nb",
      results = Seq(validImage -> "nb", brokenImage -> "nb"),
      scrollId = None,
    )

    val result = searchConverterService.asApiSearchResultV3(searchResult, "nb", None).failIfFailure

    result.results.map(_.id) should be(Seq("2"))
    result.totalCount should be(2)
  }

  test("convertHitsSkippingBroken skips hits failing with ImageConversionException") {
    val result = searchConverterService.convertHitsSkippingBroken(Seq(validImage -> "nb", brokenImage -> "nb")) {
      (image, _) =>
        if (image.id == brokenImage.id) Failure(ImageConversionException("broken"))
        else Success(image.id)
    }

    result should be(Success(Seq(validImage.id)))
  }

  test("convertHitsSkippingBroken fails on other errors") {
    val exception = new IllegalStateException("Application url is not set")
    val result    = searchConverterService.convertHitsSkippingBroken(Seq(validImage -> "nb"))((_, _) => Failure(exception))

    result should be(Failure(exception))
  }
}
