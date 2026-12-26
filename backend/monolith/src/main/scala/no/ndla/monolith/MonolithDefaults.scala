/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith

import com.typesafe.scalalogging.StrictLogging

import scala.util.Properties.{propIsSet, propOrElse, propOrNone}

/** Configuration the monolith needs and the applications' own defaults don't give: a port and a database schema for
  * each application. Only properties that aren't set are set, so the environment can override them, except that in the
  * local environment the hosts of the applications in the monolith always point at the monolith.
  */
object MonolithDefaults extends StrictLogging {
  val GatewayPortKey   = "MONOLITH__APPLICATION_PORT"
  val GatewayPort      = 30080
  val TaxonomyMgmtKey  = s"${MonolithApp.TaxonomyApi.scope}MANAGEMENT_PORT"
  val TaxonomyMgmtPort = 5001

  def gatewayPort: Int         = propOrElse(GatewayPortKey, GatewayPort.toString).toInt
  def taxonomyMgmtPort: Int    = propOrElse(TaxonomyMgmtKey, TaxonomyMgmtPort.toString).toInt
  private def isLocal: Boolean = propOrElse("NDLA_ENVIRONMENT", "local") == "local"

  def apply(enabled: Set[MonolithApp]): Unit = {
    enabled.foreach { app =>
      setIfUnset(s"${app.scope}APPLICATION_PORT", app.defaultPort.toString)
      if (app.hasDatabase) setIfUnset(s"${app.scope}META_SCHEMA", app.name.replace('-', '_').nn)
    }

    if (isLocal) {
      // Calls to taxonomy-api go over HTTP, so they must reach the one in the monolith rather than wherever the
      // environment points, and so must any other call that isn't made in-process.
      enabled.foreach(app => set(app.hostKey, s"localhost:${app.port}"))
      setIfUnset("API_GATEWAY_HOST", s"localhost:$gatewayPort")
      setIfUnset("DISABLE_WARMUP", "true")
      setIfUnset("DISABLE_LICENSE", "true")
    }
  }

  private def setIfUnset(key: String, value: String): Unit = if (!propIsSet(key)) {
    logger.info(s"Defaulting $key to '$value'")
    System.setProperty(key, value): Unit
  }

  private def set(key: String, value: String): Unit = propOrNone(key) match {
    case Some(`value`) => ()
    case previous      =>
      logger.info(s"Setting $key to '$value'${previous.fold("")(p => s" (was '$p')")}")
      System.setProperty(key, value): Unit
  }
}
