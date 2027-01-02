/*
 * Part of NDLA concept-api
 * Copyright (C) 2019 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.conceptapi

import no.ndla.common.Warmup
import no.ndla.network.tapir.NdlaTapirMain

class MainClass(
    override val props: ConceptApiProperties,
    makeRegistry: ConceptApiProperties => ComponentRegistry = new ComponentRegistry(_),
) extends NdlaTapirMain[ComponentRegistry] {
  val componentRegistry: ComponentRegistry = makeRegistry(props)

  private def warmupRequest =
    (path: String, options: Map[String, String]) => Warmup.warmupRequest(props.ApplicationPort, path, options)

  override def warmup(): Unit = {
    warmupRequest("/concept-api/v1/concepts", Map("query" -> "norge", "fallback" -> "true"))
    warmupRequest("/concept-api/v1/concepts/1", Map.empty)
    warmupRequest("/health", Map.empty)
  }

  override def beforeStart(): Unit = {
    componentRegistry.migrator.migrate()
  }
}
