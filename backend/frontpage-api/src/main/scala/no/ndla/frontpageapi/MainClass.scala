/*
 * Part of NDLA frontpage-api
 * Copyright (C) 2018 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.frontpageapi

import no.ndla.common.Warmup
import no.ndla.network.tapir.NdlaTapirMain

class MainClass(
    override val props: FrontpageApiProperties,
    makeRegistry: FrontpageApiProperties => ComponentRegistry = new ComponentRegistry(_),
) extends NdlaTapirMain[ComponentRegistry] {
  val componentRegistry: ComponentRegistry = makeRegistry(props)

  override def beforeStart(): Unit = {
    componentRegistry.migrator.migrate()
  }

  private def warmupRequest   = (path: String) => Warmup.warmupRequest(props.ApplicationPort, path, Map.empty)
  override def warmup(): Unit = {
    warmupRequest("/frontpage-api/v1/frontpage")
    warmupRequest("/frontpage-api/v1/subjectpage/1")
    warmupRequest("/health")
  }
}
