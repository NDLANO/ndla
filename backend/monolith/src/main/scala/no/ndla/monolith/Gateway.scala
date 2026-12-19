/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith

import no.ndla.common.Clock
import no.ndla.common.auth.Permission
import no.ndla.common.configuration.BaseProps
import no.ndla.network.tapir.*
import sttp.client4.{DefaultSyncBackend, SyncBackend, asByteArrayAlways, basicRequest}
import sttp.model.Uri.QuerySegment
import sttp.model.{Header, HeaderNames, Method, StatusCode, Uri}
import sttp.shared.Identity
import sttp.tapir.*
import sttp.tapir.server.ServerEndpoint

/** Configuration of the gateway server, scoped by `MONOLITH__`. */
class MonolithProps extends BaseProps {
  override def ApplicationName: String          = "monolith"
  override def ApplicationPort: Int             = MonolithDefaults.gatewayPort
  override val ndlaAuth0Scopes: Seq[Permission] = Seq.empty
  // The gateway has nothing of its own to warm up.
  override def disableWarmup: Boolean = true
}

/** Serves the endpoints of several applications as one server, like the api-gateway does in a cluster. */
class EndpointsController(serverEndpoints: => List[ServerEndpoint[Any, Identity]])(using ErrorHandling)
    extends TapirController {
  override val enableSwagger: Boolean                              = false
  override protected val prefix: EndpointInput[Unit]               = emptyInput
  override val endpoints: List[ServerEndpoint[Any, Eff]]           = List.empty
  override lazy val builtEndpoints: List[ServerEndpoint[Any, Eff]] = serverEndpoints
}

/** One server for the frontends: every application's public endpoints (their paths start with the application's name),
  * taxonomy-api under `/taxonomy`, and a readiness check that covers all of them. The applications' internal endpoints
  * stay on their own ports.
  */
class GatewayRegistry(
    properties: MonolithProps,
    apps: => List[(MonolithApp, TapirApplication[?])],
    taxonomy: Option[TaxonomyLauncher],
) extends TapirApplication[MonolithProps] {
  given props: MonolithProps         = properties
  given clock: Clock                 = new Clock
  given errorHelpers: ErrorHelpers   = new ErrorHelpers
  given errorHandling: ErrorHandling = new ErrorHandling {
    override def handleErrors: PartialFunction[Throwable, AllErrors] = PartialFunction.empty
  }

  given healthController: TapirHealthController = new TapirHealthController {
    override protected def checkAppReadiness(): Either[String, String] = {
      val notReady =
        apps.flatMap((app, registry) => registry.healthController.checkReadiness().left.toOption.map(app.name -> _)) ++
          taxonomy.flatMap(_.readiness().left.toOption.map(MonolithApp.TaxonomyApi.name -> _))
      if (notReady.isEmpty) Right("Ready")
      else Left(notReady.map((name, reason) => s"$name: $reason").mkString("\n"))
    }
  }

  private def publicEndpoints: List[ServerEndpoint[Any, Identity]] = apps.flatMap { (app, registry) =>
    registry
      .swagger
      .allServices
      .flatMap(_.builtEndpoints)
      .filter(_.showPathTemplate(showQueryParam = None).startsWith(s"/${app.name}/"))
  }

  given swaggerInfo: SwaggerInfo = SwaggerInfo(
    prefix = "monolith",
    description = "The NDLA applications running in one JVM. Each application documents its own api.",
  )
  given swagger: SwaggerController = new SwaggerController()

  given services: List[TapirController] = List(
    EndpointsController(publicEndpoints ++ taxonomy.map(_ => TaxonomyProxy.endpoint(MonolithApp.TaxonomyApi.port))),
    healthController,
  )
  given ndlaServer: NdlaServer = new NdlaServer
}

class GatewayMain(registry: GatewayRegistry) extends NdlaTapirMain[GatewayRegistry] {
  override val props: BaseProps                   = registry.props
  override val componentRegistry: GatewayRegistry = registry
  override def warmup(): Unit                     = ()
  override def beforeStart(): Unit                = ()
}

/** Forwards `/taxonomy/...` to taxonomy-api without the prefix, as the api-gateway does. */
object TaxonomyProxy {
  private val backend: SyncBackend = DefaultSyncBackend()
  private val hopByHop             = Set(
    HeaderNames.Connection,
    HeaderNames.ContentLength,
    HeaderNames.Host,
    HeaderNames.TransferEncoding,
    "Keep-Alive",
    "Upgrade",
  ).map(_.toLowerCase)

  private def forwardable(headers: Seq[Header]): Seq[Header] =
    headers.filterNot(h => hopByHop.contains(h.name.toLowerCase))

  /** taxonomy-api redirects to its own paths, which clients reach under `/taxonomy`. The `Location` of a created
    * resource is left as it is, since clients parse the id out of it.
    */
  private def prefixRedirect(status: StatusCode, headers: Seq[Header]): Seq[Header] =
    if (!status.isRedirect) headers
    else headers.map { h =>
      if (h.is(HeaderNames.Location) && h.value.startsWith("/")) Header(h.name, s"/taxonomy${h.value}")
      else h
    }

  def endpoint(port: Int): ServerEndpoint[Any, Identity] = sttp
    .tapir
    .endpoint
    .in("taxonomy")
    .in(paths)
    .in(extractFromRequest(_.uri.querySegments))
    .in(extractFromRequest(_.method))
    .in(headers)
    .in(byteArrayBody)
    .out(statusCode)
    .out(headers)
    .out(byteArrayBody)
    .serverLogicSuccess[Identity] { (path: List[String], query: Seq[QuerySegment], method: Method, reqHeaders, body) =>
      // The query is forwarded as it came, in its order and with its encoding.
      val uri     = Uri("localhost", port).scheme("http").withPath(path).addQuerySegments(query)
      val request = basicRequest
        .method(method, uri)
        .headers(forwardable(reqHeaders)*)
        .response(asByteArrayAlways)
        .followRedirects(false)
      val response = (
        if (body.isEmpty) request
        else request.body(body)
      ).send(backend)
      (response.code, prefixRedirect(response.code, forwardable(response.headers)).toList, response.body)
    }
}
