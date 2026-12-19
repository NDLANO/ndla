/*
 * Part of NDLA oembed-proxy
 * Copyright (C) 2016 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.oembedproxy

import no.ndla.common.Warmup
import no.ndla.network.tapir.NdlaTapirMain

class MainClass(
    override val props: OEmbedProxyProperties,
    makeRegistry: OEmbedProxyProperties => ComponentRegistry = new ComponentRegistry(_),
) extends NdlaTapirMain[ComponentRegistry] {
  val componentRegistry: ComponentRegistry = makeRegistry(props)

  private def warmupRequest   = (path, params) => Warmup.warmupRequest(props.ApplicationPort, path, params)
  override def warmup(): Unit = {
    warmupRequest("/oembed-proxy/v1/oembed", Map("url" -> "https://ndla.no/article/1"))
    warmupRequest("/health", Map.empty)
  }

  override def beforeStart(): Unit = componentRegistry.providerService.loadProviders(): Unit
}
