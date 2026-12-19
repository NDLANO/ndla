/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith

import com.sun.net.httpserver.{HttpExchange, HttpServer}
import no.ndla.common.auth.Permission
import no.ndla.common.configuration.BaseProps
import no.ndla.network.tapir.RunningServer
import no.ndla.scalatestsuite.UnitTestSuite
import sttp.client4.quick.*

import java.net.InetSocketAddress
import java.nio.charset.StandardCharsets
import java.util.concurrent.atomic.AtomicReference

/** The gateway in front of a stand-in for taxonomy-api. */
class GatewayTest extends UnitTestSuite {
  given props: BaseProps = new BaseProps {
    override def ApplicationName: String          = "gateway-test"
    override def ApplicationPort: Int             = 1
    override val ndlaAuth0Scopes: Seq[Permission] = Seq.empty
  }

  case class Received(method: String, path: String, query: Option[String], versionHash: Option[String], body: String)

  private val taxonomyPort = findFreePort
  private val gatewayPort  = findFreePort
  private val received     = AtomicReference[Option[Received]](None)
  private val ready        = AtomicReference[Boolean](true)

  private val taxonomy                       = HttpServer.create(InetSocketAddress("localhost", taxonomyPort), 0).nn
  private var gateway: Option[RunningServer] = None

  private def respond(exchange: HttpExchange, status: Int, body: String, headers: (String, String)*): Unit = {
    headers.foreach((name, value) => exchange.getResponseHeaders.nn.add(name, value))
    val bytes = body.getBytes(StandardCharsets.UTF_8).nn
    exchange.sendResponseHeaders(status, bytes.length.toLong)
    exchange.getResponseBody.nn.write(bytes)
    exchange.close()
  }

  override def beforeAll(): Unit = {
    super.beforeAll()
    taxonomy.createContext(
      "/",
      nullableExchange => {
        val exchange = nullableExchange.nn
        val uri      = exchange.getRequestURI.nn
        if (uri.getPath == "/actuator/health/readiness") {
          if (ready.get().nn) respond(exchange, 200, """{"status":"UP"}""")
          else respond(exchange, 503, """{"status":"DOWN"}""")
        } else {
          received.set(
            Some(
              Received(
                method = exchange.getRequestMethod.nn,
                path = uri.getPath.nn,
                query = Option(uri.getRawQuery),
                versionHash = Option(exchange.getRequestHeaders.nn.getFirst("VersionHash")),
                body = String(exchange.getRequestBody.nn.readAllBytes(), StandardCharsets.UTF_8),
              )
            )
          )
          if (exchange.getRequestMethod == "POST") respond(exchange, 201, "", "Location" -> "/v1/nodes/urn:node:1")
          else if (uri.getPath == "/v1/subjects") respond(exchange, 308, "", "Location" -> "/v1/nodes?nodeType=SUBJECT")
          else respond(exchange, 200, """[{"id":"urn:subject:1"}]""", "Content-Type"    -> "application/json")
        }
      },
    ): Unit
    taxonomy.start()

    System.setProperty(MonolithDefaults.GatewayPortKey, gatewayPort.toString): Unit
    System.setProperty(s"${MonolithApp.TaxonomyApi.scope}APPLICATION_PORT", taxonomyPort.toString): Unit
    val registry = GatewayRegistry(MonolithProps(), List.empty, Some(TaxonomyLauncher(taxonomyPort, taxonomyPort)))
    gateway = Some(GatewayMain(registry).start(installShutdownHook = false).get)
  }

  override def afterAll(): Unit = {
    gateway.foreach(_.stop())
    taxonomy.stop(0)
    System.clearProperty(MonolithDefaults.GatewayPortKey): Unit
    System.clearProperty(s"${MonolithApp.TaxonomyApi.scope}APPLICATION_PORT"): Unit
    super.afterAll()
  }

  test("That /taxonomy is forwarded to taxonomy-api without the prefix") {
    val response = quickRequest
      .get(uri"http://localhost:$gatewayPort/taxonomy/v1/nodes?nodeType=SUBJECT&language=nb")
      .header("VersionHash", "abc")
      .send()

    response.code.code should be(200)
    response.body should be("""[{"id":"urn:subject:1"}]""")
    response.header("Content-Type") should be(Some("application/json"))
    received.get().nn should
      be(Some(Received("GET", "/v1/nodes", Some("nodeType=SUBJECT&language=nb"), Some("abc"), "")))
  }

  test("That the method, body and response headers are forwarded") {
    val response = quickRequest
      .post(uri"http://localhost:$gatewayPort/taxonomy/v1/nodes")
      .body("""{"name":"Node"}""")
      .header("Content-Type", "application/json")
      .send()

    response.code.code should be(201)
    response.header("Location") should be(Some("/v1/nodes/urn:node:1"))
    received.get().nn.map(r => (r.method, r.path, r.body)) should be(Some(("POST", "/v1/nodes", """{"name":"Node"}""")))
  }

  test("That redirects reach the client, pointing at a path the gateway serves") {
    val request = quickRequest.get(uri"http://localhost:$gatewayPort/taxonomy/v1/subjects")

    val redirect = request.followRedirects(false).send()
    redirect.code.code should be(308)
    redirect.header("Location") should be(Some("/taxonomy/v1/nodes?nodeType=SUBJECT"))

    request.send().code.code should be(200)
    received.get().nn.map(r => (r.path, r.query)) should be(Some(("/v1/nodes", Some("nodeType=SUBJECT"))))
  }

  test("That the gateway is ready only when taxonomy-api is") {
    quickRequest.get(uri"http://localhost:$gatewayPort/health/readiness").send().code.code should be(200)
    ready.set(false)
    quickRequest.get(uri"http://localhost:$gatewayPort/health/readiness").send().code.code should be(500)
    ready.set(true)
  }
}
