/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith

import no.ndla.articleapi.ArticleApiProperties
import no.ndla.common.model.api.MyNDLABundleDTO
import no.ndla.common.model.domain.ResourceType
import no.ndla.learningpathapi.integration.HttpOembedProxyClient
import no.ndla.myndlaapi.integration.HttpLearningPathApiClient as HttpMyndlaLearningPathApiClient
import no.ndla.network.clients.{HttpFrontpageApiClient, HttpMyNDLAApiClient, HttpSearchApiClient}
import no.ndla.network.model.HttpRequestException
import no.ndla.network.tapir.auth.TokenUser
import no.ndla.scalatestsuite.{DatabaseIntegrationSuite, ElasticsearchIntegrationSuite, RedisIntegrationSuite}
import no.ndla.searchapi.integration.{
  HttpArticleApiClient,
  HttpDraftApiClient,
  HttpDraftConceptApiClient,
  HttpLearningPathApiClient,
}
import sttp.client4.quick.*

import scala.util.{Failure, Success, Try}

/** Starts every Scala application in one JVM, like `./mill monolith.run` does, and checks that the in-process clients
  * answer exactly like their HTTP counterparts. The monolith serves the HTTP endpoints too, so both kinds of client
  * call the same running applications.
  */
class MonolithIntegrationTest extends DatabaseIntegrationSuite, ElasticsearchIntegrationSuite, RedisIntegrationSuite {
  override lazy val props: ArticleApiProperties = new ArticleApiProperties

  private val enabled: Set[MonolithApp] = MonolithApp.values.toSet - MonolithApp.TaxonomyApi
  private val gatewayPort: Int          = findFreePort

  private var running: Option[RunningMonolith] = None
  private def monolith: Monolith               = running.get.monolith

  override def beforeAll(): Unit = {
    super.beforeAll()
    val pgc = pgConnectionInfo.get

    Map(
      "NDLA_ENVIRONMENT"               -> "local",
      "DISABLE_WARMUP"                 -> "true",
      "SEARCH_SERVER"                  -> elasticSearchHost,
      "REDIS_HOST"                     -> "localhost",
      "REDIS_PORT"                     -> redisPort.get.toString,
      "BRIGHTCOVE_ACCOUNT_ID"          -> "123",
      "BRIGHTCOVE_PLAYER_ID"           -> "123",
      "BRIGHTCOVE_API_CLIENT_ID"       -> "123",
      "BRIGHTCOVE_API_CLIENT_SECRET"   -> "123",
      "AUTH0_MANAGEMENT_CLIENT_ID"     -> "123",
      "AUTH0_MANAGEMENT_CLIENT_SECRET" -> "123",
      "MATOMO_URL"                     -> "http://localhost",
      "MATOMO_SITE_ID"                 -> "1",
      "MATOMO_API_TOKEN"               -> "123",
      MonolithDefaults.GatewayPortKey  -> gatewayPort.toString,
      // S3 points nowhere, so the buckets are unreachable whatever AWS access the machine running the test has.
      "aws.endpointUrlS3"   -> s"http://localhost:$findFreePort",
      "aws.region"          -> "eu-west-1",
      "aws.accessKeyId"     -> "test",
      "aws.secretAccessKey" -> "test",
    ).foreach((key, value) => System.setProperty(key, value))

    enabled.foreach { app =>
      System.setProperty(s"${app.scope}APPLICATION_PORT", findFreePort.toString)
      if (app.hasDatabase) {
        Map(
          "META_SERVER"    -> pgc.host,
          "META_PORT"      -> pgc.port.toString,
          "META_RESOURCE"  -> pgc.databaseName,
          "META_USER_NAME" -> pgc.username,
          "META_PASSWORD"  -> pgc.password,
          "META_SCHEMA"    -> s"${app.name.replace('-', '_')}_monolith_it",
        ).foreach((key, value) => System.setProperty(s"${app.scope}$key", value))
      }
    }

    running = Some(Launcher.start(enabled, installShutdownHook = false).get)
  }

  override def afterAll(): Unit = {
    running.foreach(_.stop())
    super.afterAll()
  }

  /** What a client call came to: its value, or the status code of the response it failed with. */
  private def outcome[T](result: Try[T]): Either[Int, T] = result match {
    case Success(value)                    => Right(value)
    case Failure(ex: HttpRequestException) => Left(ex.code)
    case Failure(ex)                       => fail(s"Expected a value or an HTTP failure, got $ex")
  }

  private def get(url: String) = quickRequest.get(uri"$url").send()

  test("That every application is ready, and the gateway is ready only when all of them are") {
    // image-api and audio-api are only ready when they can reach their S3 bucket, which the test has none of.
    val withoutBucket = Set(MonolithApp.ImageApi, MonolithApp.AudioApi)
    (enabled -- withoutBucket).foreach(app =>
      get(s"http://localhost:${app.port}/health/readiness").code.code should be(200)
    )
    withoutBucket.foreach(app => get(s"http://localhost:${app.port}/health/readiness").code.code should be(500))

    val gatewayReadiness = get(s"http://localhost:$gatewayPort/health/readiness")
    gatewayReadiness.code.code should be(500)
    gatewayReadiness.body.linesIterator.toList should contain theSameElementsAs
      List("image-api: Image storage unavailable", "audio-api: Audio storage unavailable")
  }

  test("That the gateway serves the applications' public endpoints, but not their internal ones") {
    get(s"http://localhost:$gatewayPort/article-api/v2/articles/424242").code.code should be(404)
    get(s"http://localhost:$gatewayPort/frontpage-api/v1/subjectpage/424242").code.code should be(404)
    get(s"http://localhost:$gatewayPort/learningpath-api/api-docs").code.code should be(200)
    get(s"http://localhost:$gatewayPort/intern/dump/article").code.code should be(404)
    get(s"http://localhost:${MonolithApp.ArticleApi.port}/intern/dump/article").code.code should be(200)
  }

  test("That the myndla-api client answers like over HTTP") {
    val search = monolith.searchApi.componentRegistry
    val http   = new HttpMyNDLAApiClient(using search.props, search.ndlaClient)
    val local  = search.myndlaApiClient

    outcome(local.getMyNDLABundle) should be(outcome(http.getMyNDLABundle))
    outcome(local.getMyNDLABundle) should be(Right(MyNDLABundleDTO(Map.empty)))
    outcome(local.getStatsFor("1", List(ResourceType.Article))) should
      be(outcome(http.getStatsFor("1", List(ResourceType.Article))))
  }

  test("That the frontpage-api client fails like over HTTP") {
    val search = monolith.searchApi.componentRegistry
    val http   = new HttpFrontpageApiClient(using search.props, search.ndlaClient)

    outcome(search.frontpageApiClient.getSubjectPage(424242)) should be(outcome(http.getSubjectPage(424242)))
    outcome(search.frontpageApiClient.getSubjectPage(424242)) should be(Left(404))
  }

  test("That search-api's dump clients answer like over HTTP") {
    val search = monolith.searchApi.componentRegistry
    val props  = search.props
    val client = search.ndlaClient

    val articles      = new HttpArticleApiClient(props.ArticleApiUrl)(using client, props)
    val drafts        = new HttpDraftApiClient(props.DraftApiUrl)(using client, props)
    val concepts      = new HttpDraftConceptApiClient(props.ConceptApiUrl)(using client, props)
    val learningpaths = new HttpLearningPathApiClient(props.LearningpathApiUrl)(using props, client)

    outcome(search.articleApiClient.getSingle(424242)) should be(outcome(articles.getSingle(424242)))
    outcome(search.draftApiClient.getSingle(424242)) should be(outcome(drafts.getSingle(424242)))
    outcome(search.draftConceptApiClient.getSingle(424242)) should be(outcome(concepts.getSingle(424242)))
    outcome(search.learningPathApiClient.getSingle(424242)) should be(outcome(learningpaths.getSingle(424242)))
    outcome(search.articleApiClient.getSingle(424242)) should be(Left(404))

    outcome(search.articleApiClient.getChunkSource.map(_.totalCount)) should
      be(outcome(articles.getChunkSource.map(_.totalCount)))
    outcome(search.learningPathApiClient.getChunkSource.map(_.totalCount)) should
      be(outcome(learningpaths.getChunkSource.map(_.totalCount)))
  }

  test("That the learningpath-api client answers like over HTTP") {
    val myndla = monolith.myndlaApi.componentRegistry
    val http   = new HttpMyndlaLearningPathApiClient(using myndla.ndlaClient, myndla.props)

    outcome(myndla.learningPathApiClient.getStats) should be(outcome(http.getStats))
  }

  test("That the search-api client fails like over HTTP") {
    val article = monolith.articleApi.componentRegistry
    val http    = new HttpSearchApiClient(article.props.SearchApiUrl)(using article.ndlaClient)
    val user    = TokenUser.SystemUser

    outcome(article.searchApiClient.convertGrepCodes(Seq("KE1"), user)) should
      be(outcome(http.convertGrepCodes(Seq("KE1"), user)))
  }

  test("That the oembed-proxy client fails like over HTTP") {
    val learningpath = monolith.learningpathApi.componentRegistry
    val http         = new HttpOembedProxyClient(using learningpath.ndlaClient, learningpath.props)

    outcome(learningpath.oembedProxyClient.getIframeUrl("not a url")) should be(outcome(http.getIframeUrl("not a url")))
  }
}
