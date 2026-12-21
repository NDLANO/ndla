/*
 * Part of NDLA integration-tests
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.integrationtests.articleapi.myndlaapi

import no.ndla.articleapi.{ArticleApiProperties, TestData as ArticleTestData}
import no.ndla.common.CirceUtil
import no.ndla.common.configuration.Prop
import no.ndla.common.model.NDLADate
import no.ndla.common.model.domain.Availability
import no.ndla.integrationtests.UnitSuite
import no.ndla.myndlaapi.model.api.FeideAccessTokenDTO
import no.ndla.myndlaapi.{ComponentRegistry, MyNdlaApiProperties}
import no.ndla.network.NdlaClient
import no.ndla.network.clients.{FeideApiClient, FeideExtendedUserInfo}
import no.ndla.network.model.FeideUserWrapper
import no.ndla.network.tapir.auth.FeideAuth
import no.ndla.scalatestsuite.{DatabaseIntegrationSuite, RedisIntegrationSuite}
import no.ndla.tapirtesting.{ApiServerSuite, FeideAuthTest, FeideAuthTestData}
import no.ndla.{articleapi, myndlaapi}
import no.ndla.testbase.NullSafeMockito.{eqTo, when, withSettings}
import org.mockito.quality.Strictness
import org.scalatestplus.mockito.MockitoSugar
import sttp.client4.quick.*

import scala.util.control.NonFatal
import scala.util.{Failure, Success, Try}

class ArticleApiMyndlaIntegrationTest
    extends DatabaseIntegrationSuite,
      RedisIntegrationSuite,
      UnitSuite,
      ApiServerSuite,
      MockitoSugar {
  override def setPropEnv(key: String, value: String): String = {
    sys.props.put(key, value)
    value
  }

  implicit lazy val ndlaClient: NdlaClient = new NdlaClient

  lazy val myndlaApiPort: Int  = findFreePort
  lazy val articleApiPort: Int = findFreePort
  val articleSchema: String    = "article_testschema"
  val myndlaSchema: String     = "myndla_testschema"

  override lazy val schemaName: String = articleSchema
  val pgc: PgConnectionInfo            = pgConnectionInfo.get

  val myndlaApiProperties: MyNdlaApiProperties = new MyNdlaApiProperties {
    override def ApplicationPort: Int = myndlaApiPort

    override val MetaServer: Prop[String]   = propFromTestValue("META_SERVER", pgc.host)
    override val MetaResource: Prop[String] = propFromTestValue("META_RESOURCE", pgc.databaseName)
    override val MetaUserName: Prop[String] = propFromTestValue("META_USER_NAME", pgc.username)
    override val MetaPassword: Prop[String] = propFromTestValue("META_PASSWORD", pgc.password)
    override val MetaPort: Prop[Int]        = propFromTestValue("META_PORT", pgc.port)
    override val MetaSchema: Prop[String]   = propFromTestValue("META_SCHEMA", myndlaSchema)

    override def RedisHost: String                  = "localhost"
    override def RedisPort: Int                     = redisPort.get
    override def MetaMigrationTable: Option[String] = Some("myndla_schema_version")
    override def disableWarmup: Boolean             = true
  }

  val articleApiProperties: ArticleApiProperties = new ArticleApiProperties {
    override def ApplicationPort: Int              = articleApiPort
    override val MetaServer: Prop[String]          = propFromTestValue("META_SERVER", pgc.host)
    override val MetaResource: Prop[String]        = propFromTestValue("META_RESOURCE", pgc.databaseName)
    override val MetaUserName: Prop[String]        = propFromTestValue("META_USER_NAME", pgc.username)
    override val MetaPassword: Prop[String]        = propFromTestValue("META_PASSWORD", pgc.password)
    override val MetaPort: Prop[Int]               = propFromTestValue("META_PORT", pgc.port)
    override val MetaSchema: Prop[String]          = propFromTestValue("META_SCHEMA", articleSchema)
    override val BrightcoveAccountId: Prop[String] = propFromTestValue("BRIGHTCOVE_ACCOUNT_ID", "123")
    override val BrightcovePlayerId: Prop[String]  = propFromTestValue("BRIGHTCOVE_PLAYER_ID", "123")
    override def MyNDLAApiHost: String             = s"localhost:$myndlaApiPort"
    override def disableWarmup: Boolean            = true
  }
  override lazy val props: ArticleApiProperties = new ArticleApiProperties
  given ArticleApiProperties                    = articleApiProperties

  var articleApi: articleapi.MainClass = scala.compiletime.uninitialized
  var myndlaApi: myndlaapi.MainClass   = scala.compiletime.uninitialized
  lazy val articleApiBaseUrl: String   = s"http://localhost:${articleApiProperties.ApplicationPort}"
  lazy val myndlaApiBaseUrl: String    = s"http://localhost:${myndlaApiProperties.ApplicationPort}"

  val studentFeide: FeideUserWrapper  = FeideAuthTestData.AsbjornElev
  val studentFeideAccessToken: String = "access-token-1"
  val teacherFeide: FeideUserWrapper  = FeideAuthTestData.FrankForeleser
  val teacherFeideAccessToken: String = "access-token-2"

  override def beforeAll(): Unit = {
    super.beforeAll()
    try articleApiProperties.throwIfFailedProps()
    catch {
      case NonFatal(ex) =>
        println(s"articleApiProperties.throwIfFailedProps failed: ${ex.getMessage}");
        ex.printStackTrace()
    }
    try myndlaApiProperties.throwIfFailedProps()
    catch {
      case NonFatal(ex) =>
        println(s"myndlaApiProperties.throwIfFailedProps failed: ${ex.getMessage}");
        ex.printStackTrace()
    }
    myndlaApi = new myndlaapi.MainClass(myndlaApiProperties) {
      override val componentRegistry: ComponentRegistry = new ComponentRegistry(myndlaApiProperties) {
        override implicit lazy val feideApiClient: FeideApiClient =
          mock[FeideApiClient](withSettings.strictness(Strictness.LENIENT).nn)
        override implicit lazy val feideAuth: FeideAuth = FeideAuthTest()
      }
    }

    articleApi = new articleapi.MainClass(articleApiProperties) {
      override val componentRegistry: articleapi.ComponentRegistry =
        new articleapi.ComponentRegistry(articleApiProperties) {
          override implicit lazy val feideAuth: FeideAuth = FeideAuthTest()
        }
    }
    when(myndlaApi.componentRegistry.feideApiClient.getFeideExtendedUser(eqTo(teacherFeideAccessToken))).thenReturn(
      Success(FeideExtendedUserInfo("", Seq("employee"), Some("employee"), "email@ndla.no", Some(Seq("email@ndla.no"))))
    )
    when(myndlaApi.componentRegistry.feideApiClient.getFeideGroupsAndOrganization(eqTo(teacherFeideAccessToken)))
      .thenReturn(Success((Seq.empty, "org")))

    when(myndlaApi.componentRegistry.feideApiClient.getFeideExtendedUser(eqTo(studentFeideAccessToken))).thenReturn(
      Success(FeideExtendedUserInfo("", Seq(), None, "email@ndla.no", Some(Seq("email@ndla.no"))))
    )
    when(myndlaApi.componentRegistry.feideApiClient.getFeideGroupsAndOrganization(eqTo(studentFeideAccessToken)))
      .thenReturn(Success((Seq.empty, "org")))

    startServer(myndlaApi)
    startServer(articleApi)
    println(s"Article API port: $articleApiPort, MyNDLA API port: $myndlaApiPort")
  }

  override def afterAll(): Unit = {
    super.afterAll()
  }

  class LocalArticleApiTestData {
    implicit lazy val props: ArticleApiProperties = articleApiProperties
    val td                                        = new ArticleTestData

    def setupArticles(): Try[Boolean] = (1L to 10)
      .map(id => {
        articleApi
          .componentRegistry
          .articleRepository
          .updateArticleFromDraftApi(
            td.sampleDomainArticle
              .copy(
                id = Some(id),
                externalIds = Some(List(s"1$id")),
                created = NDLADate.fromUnixTime(0),
                updated = NDLADate.fromUnixTime(0),
                published = NDLADate.fromUnixTime(0),
              )
          )(using articleApi.componentRegistry.dbUtility.autoSession)
      })
      .collectFirst { case Failure(ex) =>
        Failure(ex)
      }
      .getOrElse(Success(true))
  }

  val dataFixer = new LocalArticleApiTestData

  test("teacher-only article works only if authorized as teacher") {
    val article = dataFixer
      .td
      .sampleDomainArticle
      .copy(
        id = Some(123L),
        externalIds = Some(List("123")),
        created = NDLADate.fromUnixTime(0),
        updated = NDLADate.fromUnixTime(0),
        published = NDLADate.fromUnixTime(0),
        availability = Availability.teacher,
      )
    val insertResult = articleApi
      .componentRegistry
      .articleRepository
      .updateArticleFromDraftApi(article)(using articleApi.componentRegistry.dbUtility.autoSession)

    insertResult.isSuccess should be(true)

    Seq((teacherFeide, teacherFeideAccessToken), (studentFeide, studentFeideAccessToken)).foreach {
      (feide, accessToken) =>
        val body = CirceUtil.toJsonString(FeideAccessTokenDTO(accessToken))
        quickRequest
          .put(uri"$myndlaApiBaseUrl/myndla-api/v1/users")
          .header("FeideAuthorization", s"Bearer ${feide.idToken.originalToken}")
          .body(body)
          .send()
    }

    val teacherResponse = quickRequest
      .get(uri"$articleApiBaseUrl/article-api/v2/articles/123")
      .header("FeideAuthorization", s"Bearer ${teacherFeide.idToken.originalToken}")
      .send()

    val studentResponse = quickRequest
      .get(uri"$articleApiBaseUrl/article-api/v2/articles/123")
      .header("FeideAuthorization", s"Bearer ${studentFeide.idToken.originalToken}")
      .send()
    val unauthedResponse = quickRequest.get(uri"$articleApiBaseUrl/article-api/v2/articles/123").send()

    teacherResponse.code.code should be(200)
    studentResponse.code.code should be(403)
    unauthedResponse.code.code should be(401)
  }
}
