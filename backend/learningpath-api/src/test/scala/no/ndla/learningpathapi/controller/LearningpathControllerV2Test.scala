/*
 * Part of NDLA learningpath-api
 * Copyright (C) 2016 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.learningpathapi.controller

import no.ndla.common.model.api.learningpath.{
  TitleDTO,
  DescriptionDTO,
  IntroductionDTO,
  LearningPathTagsDTO,
  CopyrightDTO,
  MyLearningPathsResultDTO,
}
import no.ndla.common.{CirceUtil, Clock}
import no.ndla.common.model.{NDLADate, api as commonApi}
import no.ndla.common.model.domain.learningpath.{LearningPathStatus, VerificationStatus}
import no.ndla.learningpathapi.TestData.searchSettings
import no.ndla.learningpathapi.integration.Node
import no.ndla.learningpathapi.model.api.{LearningPathSummaryV2DTO, SearchResultV2DTO}
import no.ndla.learningpathapi.model.domain.*
import no.ndla.learningpathapi.model.{api, domain}
import no.ndla.learningpathapi.{TestData, TestEnvironment, UnitSuite}
import no.ndla.mapping.License
import no.ndla.mapping.License.getLicenses
import no.ndla.network.model.CombinedUser
import no.ndla.network.tapir.{Cachable, ErrorHandling, ErrorHelpers, NdlaServer, TapirController}
import no.ndla.tapirtesting.{NdlaAuthTestTokens, TapirControllerTest}
import no.ndla.testbase.NullSafeMockito.*
import sttp.client4.quick.*

import scala.util.{Failure, Success}

class LearningpathControllerV2Test extends UnitSuite with TestEnvironment with TapirControllerTest {
  override implicit lazy val clock: Clock                    = mock[Clock]
  override implicit lazy val errorHelpers: ErrorHelpers      = new ErrorHelpers
  override implicit lazy val errorHandling: ErrorHandling    = new ControllerErrorHandling
  override implicit lazy val ndlaServer: NdlaServer          = new NdlaServer
  val controller: LearningpathControllerV2                   = new LearningpathControllerV2
  override implicit lazy val services: List[TapirController] = List(controller)

  override def beforeEach(): Unit = {
    resetMocks()
    when(clock.now()).thenCallRealMethod()
    when(searchConverterService.asApiSearchResult(any)).thenCallRealMethod()
  }

  val copyright: CopyrightDTO = CopyrightDTO(commonApi.LicenseDTO(License.CC_BY_SA.toString, None, None), List())

  val DefaultLearningPathSummary: LearningPathSummaryV2DTO = api.LearningPathSummaryV2DTO(
    1,
    None,
    TitleDTO("Tittel", "nb"),
    DescriptionDTO("", "nb"),
    IntroductionDTO("", "nb"),
    "",
    None,
    None,
    LearningPathStatus.PRIVATE,
    NDLADate.now(),
    NDLADate.now(),
    LearningPathTagsDTO(Seq(), "nb"),
    copyright,
    List("nb"),
    None,
    None,
    Seq.empty,
  )

  test("That GET / will send all query-params to the search service") {
    val query              = "hoppetau"
    val tag                = "lek"
    val language           = "nb"
    val page               = 22
    val pageSize           = 111
    val ids                = "1,2"
    val verificationStatus = VerificationStatus.EXTERNAL

    val result    = SearchResult(1, Some(1), 1, language, Seq(DefaultLearningPathSummary), None)
    val apiResult = SearchResultV2DTO(1, Some(1), 1, language, Seq(DefaultLearningPathSummary))
    when(searchConverterService.asApiSearchResult(result)).thenReturn(apiResult)

    val expectedSettings = searchSettings.copy(
      query = Some(query),
      withIdIn = List(1, 2),
      taggedWith = Some(tag),
      language = Some(language),
      sort = Sort.ByDurationDesc,
      page = Some(page),
      pageSize = Some(pageSize),
      verificationStatus = Some(verificationStatus),
    )

    when(searchService.matchingQuery(eqTo(expectedSettings))).thenReturn(Success(result))

    val queryParams = Map(
      "query"              -> query,
      "tag"                -> tag,
      "language"           -> language,
      "sort"               -> "-duration",
      "page-size"          -> s"$pageSize",
      "page"               -> s"$page",
      "ids"                -> s"$ids",
      "verificationStatus" -> s"$verificationStatus",
    )

    val res = quickRequest.get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths?$queryParams").send()
    res.code.code should be(200)
    val convertedBody = CirceUtil.unsafeParseAs[api.SearchResultV2DTO](res.body)
    convertedBody.results.head.title should equal(TitleDTO("Tittel", "nb"))
  }

  test("That GET / will handle all empty query-params as missing query params") {
    val query    = ""
    val tag      = ""
    val language = ""
    val duration = ""
    val ids      = "1,2"

    val result    = SearchResult(-1, Some(1), 1, "nb", Seq(DefaultLearningPathSummary), None)
    val apiResult = SearchResultV2DTO(-1, Some(1), 1, "nb", Seq(DefaultLearningPathSummary))
    when(searchConverterService.asApiSearchResult(result)).thenReturn(apiResult)

    when(searchService.matchingQuery(any[SearchSettings])).thenReturn(Success(result))

    val queryParams = Map("query" -> query, "tag" -> tag, "language" -> language, "sort" -> duration, "ids" -> s"$ids")
    val res         = quickRequest.get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths?$queryParams").send()
    res.code.code should be(200)
    val convertedBody = CirceUtil.unsafeParseAs[api.SearchResultV2DTO](res.body)
    convertedBody.totalCount should be(-1)

  }

  test("That POST /search will send all query-params to the search service") {
    val query    = "hoppetau"
    val tag      = "lek"
    val language = "nb"
    val page     = 22
    val pageSize = 111

    val result    = SearchResult(1, Some(page), pageSize, language, Seq(DefaultLearningPathSummary), None)
    val apiResult = SearchResultV2DTO(1, Some(page), pageSize, language, Seq(DefaultLearningPathSummary))
    when(searchConverterService.asApiSearchResult(result)).thenReturn(apiResult)

    val expectedSettings = searchSettings.copy(
      withIdIn = List(1, 2),
      query = Some(query),
      taggedWith = Some(tag),
      language = Some(language),
      sort = Sort.ByDurationDesc,
      page = Some(page),
      pageSize = Some(pageSize),
    )

    when(searchService.matchingQuery(eqTo(expectedSettings))).thenReturn(Success(result))
    val inputBody =
      s"""{"query": "$query", "tag": "$tag", "language": "$language", "page": $page, "pageSize": $pageSize, "ids": [1, 2], "sort": "-duration" }"""
    val res = quickRequest
      .post(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/search/")
      .body(inputBody)
      .send()
    res.code.code should be(200)
    val convertedBody = CirceUtil.unsafeParseAs[api.SearchResultV2DTO](res.body)
    convertedBody.results.head.title should equal(TitleDTO("Tittel", "nb"))
  }

  test("That GET /licenses with filter sat to by only returns creative common licenses") {
    val creativeCommonlicenses = getLicenses
      .filter(_.license.toString.startsWith("by"))
      .map(l => commonApi.LicenseDTO(l.license.toString, Option(l.description), l.url))
      .toSet
    val res = quickRequest
      .get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/licenses/?filter=by")
      .send()
    res.code.code should be(200)
    val convertedBody = CirceUtil.unsafeParseAs[Set[commonApi.LicenseDTO]](res.body)
    convertedBody should equal(creativeCommonlicenses)
  }

  test("That GET /licenses with filter not specified returns all licenses") {
    val allLicenses = getLicenses.map(l => commonApi.LicenseDTO(l.license.toString, Option(l.description), l.url)).toSet

    val res = quickRequest.get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/licenses/").send()
    res.code.code should be(200)
    val convertedBody = CirceUtil.unsafeParseAs[Set[commonApi.LicenseDTO]](res.body)
    convertedBody should equal(allLicenses)
  }

  test("That /with-status returns 400 if invalid status is specified") {
    when(readService.learningPathWithStatus(any[LearningPathStatus], any[CombinedUser])).thenReturn(
      Failure(InvalidLpStatusException("Bad status"))
    )

    val res = quickRequest
      .get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/status/invalidStatusHurrDurr")
      .send()
    res.code.code should be(400)

    when(readService.learningPathWithStatus(any[LearningPathStatus], any[CombinedUser])).thenReturn(Success(List.empty))

    val res2 = quickRequest
      .get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/status/UNLISTED")
      .send()
    res2.code.code should be(200)
  }

  test("That scrollId is in header, and not in body") {
    val scrollId =
      "DnF1ZXJ5VGhlbkZldGNoCgAAAAAAAAC1Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFEAAAAAAAAAthYtY2VPYWFvRFQ5aWNSbzRFYVZSTEhRAAAAAAAAALcWLWNlT2Fhb0RUOWljUm80RWFWUkxIUQAAAAAAAAC4Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFEAAAAAAAAAuRYtY2VPYWFvRFQ5aWNSbzRFYVZSTEhRAAAAAAAAALsWLWNlT2Fhb0RUOWljUm80RWFWUkxIUQAAAAAAAAC9Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFEAAAAAAAAAuhYtY2VPYWFvRFQ5aWNSbzRFYVZSTEhRAAAAAAAAAL4WLWNlT2Fhb0RUOWljUm80RWFWUkxIUQAAAAAAAAC8Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFE="
    val searchResponse = SearchResult(0, Some(1), 10, "nb", Seq.empty, Some(scrollId))
    when(searchService.matchingQuery(any[SearchSettings])).thenReturn(Success(searchResponse))

    val res = quickRequest.get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/").send()
    res.code.code should be(200)
    res.body.contains(scrollId) should be(false)
    res.header("search-context") should be(Some(scrollId))
  }

  test("That scrolling uses scroll and not searches normally") {
    reset(searchService)
    val scrollId =
      "DnF1ZXJ5VGhlbkZldGNoCgAAAAAAAAC1Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFEAAAAAAAAAthYtY2VPYWFvRFQ5aWNSbzRFYVZSTEhRAAAAAAAAALcWLWNlT2Fhb0RUOWljUm80RWFWUkxIUQAAAAAAAAC4Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFEAAAAAAAAAuRYtY2VPYWFvRFQ5aWNSbzRFYVZSTEhRAAAAAAAAALsWLWNlT2Fhb0RUOWljUm80RWFWUkxIUQAAAAAAAAC9Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFEAAAAAAAAAuhYtY2VPYWFvRFQ5aWNSbzRFYVZSTEhRAAAAAAAAAL4WLWNlT2Fhb0RUOWljUm80RWFWUkxIUQAAAAAAAAC8Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFE="
    val searchResponse = SearchResult(0, Some(1), 10, "nb", Seq.empty, Some(scrollId))

    when(searchService.scroll(anyString, anyString)).thenReturn(Success(searchResponse))

    val res = quickRequest
      .get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/?search-context=$scrollId")
      .send()
    res.code.code should be(200)

    verify(searchService, times(0)).matchingQuery(any[SearchSettings])
    verify(searchService, times(1)).scroll(eqTo(scrollId), any[String])
  }

  test("That scrolling with POST uses scroll and not searches normally") {
    reset(searchService)
    val scrollId =
      "DnF1ZXJ5VGhlbkZldGNoCgAAAAAAAAC1Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFEAAAAAAAAAthYtY2VPYWFvRFQ5aWNSbzRFYVZSTEhRAAAAAAAAALcWLWNlT2Fhb0RUOWljUm80RWFWUkxIUQAAAAAAAAC4Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFEAAAAAAAAAuRYtY2VPYWFvRFQ5aWNSbzRFYVZSTEhRAAAAAAAAALsWLWNlT2Fhb0RUOWljUm80RWFWUkxIUQAAAAAAAAC9Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFEAAAAAAAAAuhYtY2VPYWFvRFQ5aWNSbzRFYVZSTEhRAAAAAAAAAL4WLWNlT2Fhb0RUOWljUm80RWFWUkxIUQAAAAAAAAC8Fi1jZU9hYW9EVDlpY1JvNEVhVlJMSFE="
    val searchResponse = SearchResult(0, Some(1), 10, "nb", Seq.empty, Some(scrollId))

    when(searchService.scroll(anyString, anyString)).thenReturn(Success(searchResponse))

    val res = quickRequest
      .post(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/search/")
      .body(s"""{"scrollId":"$scrollId"}""")
      .send()
    res.code.code should be(200)

    verify(searchService, times(0)).matchingQuery(any[SearchSettings])
    verify(searchService, times(1)).scroll(eqTo(scrollId), any[String])
  }

  test("that initial search-context doesn't scroll") {
    reset(searchService)

    val expectedSettings = TestData
      .searchSettings
      .copy(language = Some("*"), shouldScroll = true, sort = Sort.ByTitleAsc)

    val result = domain.SearchResult(
      totalCount = 0,
      page = None,
      pageSize = 10,
      language = "all",
      results = Seq.empty,
      scrollId = Some("heiheihei"),
    )
    when(searchService.matchingQuery(any[SearchSettings])).thenReturn(Success(result))

    val res = quickRequest
      .get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/?search-context=initial")
      .send()
    res.code.code should be(200)
    verify(searchService, times(1)).matchingQuery(expectedSettings)
    verify(searchService, times(0)).scroll(any[String], any[String])
  }

  test("That GET /contains-article returns 200") {
    reset(taxonomyApiClient)

    val result = domain.SearchResult(
      totalCount = 0,
      page = None,
      pageSize = 10,
      language = "all",
      results = Seq.empty,
      scrollId = Some("heiheihei"),
    )
    when(taxonomyApiClient.queryNodes(any[Long])).thenReturn(Success(List[Node]()))
    when(searchService.containsArticle(any)).thenReturn(Success(result.results))

    val res = quickRequest
      .get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/contains-article/123")
      .send()
    res.code.code should be(200)
  }

  test("That GET /contains-article returns correct errors when id is a string or nothing") {
    reset(taxonomyApiClient)
    when(taxonomyApiClient.queryNodes(any[Long])).thenReturn(Success(List[Node]()))

    val res = quickRequest
      .get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/contains-article/hallohallo")
      .send()
    res.code.code should be(400)

    val res2 = quickRequest
      .get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/contains-article/")
      .send()
    res2.code.code should be(400)
  }

  test("That GET /ids is cacheable when content is not user specific") {
    when(readService.withIdV2List(any, any, any, any, any, any[CombinedUser])).thenReturn(
      Success(Cachable.yes(List.empty))
    )

    val res = quickRequest.get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/ids?ids=1").send()
    res.code.code should be(200)
    res.header("Cache-Control") should be(None)
    res.header("Vary") should be(Some("FeideAuthorization, Authorization"))
  }

  test("That GET /ids is private when content is user specific") {
    when(readService.withIdV2List(any, any, any, any, any, any[CombinedUser])).thenReturn(
      Success(Cachable.no(List.empty))
    )

    val res = quickRequest.get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/ids?ids=1").send()
    res.code.code should be(200)
    res.header("Cache-Control") should be(Some("private"))
  }

  test("That GET /mine uses default sort and paging when no query params are given") {
    when(readService.withOwnerV2(any, any, any, any, any, any)).thenReturn(
      Success(MyLearningPathsResultDTO(totalCount = 0, page = 1, pageSize = 10, results = Seq.empty))
    )

    val res = quickRequest
      .get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/mine")
      .header("Authorization", s"Bearer ${NdlaAuthTestTokens.NoPermissions}")
      .send()
    res.code.code should be(200)
    verify(readService, times(1)).withOwnerV2(any, any, any, eqTo(MyLearningPathsSort.ByCreatedDesc), eqTo(10), eqTo(1))
  }

  test("That GET /mine sends sort and paging query params to the read service") {
    when(readService.withOwnerV2(any, any, any, any, any, any)).thenReturn(
      Success(MyLearningPathsResultDTO(totalCount = 0, page = 3, pageSize = 25, results = Seq.empty))
    )

    val res = quickRequest
      .get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/mine?sort=created&page=3&page-size=25")
      .header("Authorization", s"Bearer ${NdlaAuthTestTokens.NoPermissions}")
      .send()
    res.code.code should be(200)
    verify(readService, times(1)).withOwnerV2(any, any, any, eqTo(MyLearningPathsSort.ByCreatedAsc), eqTo(25), eqTo(3))
  }

  test("That GET /mine returns 400 for invalid sort and paging query params") {
    for ((key, value) <- List("page" -> "0", "page-size" -> "-1", "sort" -> "invalid")) {
      val res = quickRequest
        .get(uri"http://localhost:$serverPort/learningpath-api/v2/learningpaths/mine?$key=$value")
        .header("Authorization", s"Bearer ${NdlaAuthTestTokens.NoPermissions}")
        .send()
      res.code.code should be(400)
    }
    verify(readService, never).withOwnerV2(any, any, any, any, any, any)
  }
}
