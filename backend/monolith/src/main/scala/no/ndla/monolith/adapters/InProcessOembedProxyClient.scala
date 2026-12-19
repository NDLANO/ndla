/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith.adapters

import no.ndla.common.configuration.BaseProps
import no.ndla.learningpathapi.integration.{OembedProxyClient, OembedResponse}
import no.ndla.learningpathapi.model.domain.InvalidOembedResponse
import no.ndla.oembedproxy.ComponentRegistry
import sttp.model.Method

import java.net.URLEncoder
import java.nio.charset.StandardCharsets
import scala.util.{Failure, Success, Try}

/** learningpath-api's [[OembedProxyClient]] that calls oembed-proxy in this JVM. */
class InProcessOembedProxyClient(oembed: => ComponentRegistry)(using props: BaseProps) extends OembedProxyClient {
  private lazy val target = InProcessTarget(props.ApiGatewayHost, oembed.errorHandling, oembed.errorHelpers)

  override protected def getOembed(url: String): Try[OembedResponse] = {
    val encodedUrl = URLEncoder.encode(url, StandardCharsets.UTF_8)
    target
      .callTry(Method.GET, s"/oembed-proxy/v1/oembed?url=$encodedUrl")(oembed.oEmbedService.get(url, None, None))
      .flatMap(
        _.html match {
          case Some(html) => Success(OembedResponse(html))
          case None       => Failure(InvalidOembedResponse(s"The oEmbed response for '$url' had no html"))
        }
      )
  }
}
