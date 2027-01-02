/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith

import com.typesafe.scalalogging.StrictLogging
import no.ndla.common.Environment.setPropsFromEnv
import no.ndla.common.errors.ExceptionLogHandler
import no.ndla.monolith.MonolithApp.TaxonomyApi
import no.ndla.network.tapir.{NdlaTapirMain, RunningServer, TapirApplication}
import org.apache.logging.log4j.core.LoggerContext
import org.apache.logging.log4j.jul.Log4jBridgeHandler

import java.util.concurrent.{Executors, LinkedBlockingQueue}
import scala.concurrent.duration.Duration
import scala.concurrent.{Await, ExecutionContext, Future}
import scala.util.{Failure, Success, Try}

object Main {
  def main(args: Array[String]): Unit = ExceptionLogHandler.default {
    setPropsFromEnv()
    Log4jBridgeHandler.install(true, null, true)
    for {
      enabled <- MonolithApp.enabled
      running <- Launcher.start(enabled, installShutdownHook = true)
      _       <- running.awaitTermination()
    } yield ()
  }
}

object Launcher extends StrictLogging {

  /** Starts taxonomy-api, then the Scala applications, then the gateway. Returns once all of them serve requests. */
  def start(enabled: Set[MonolithApp], installShutdownHook: Boolean): Try[RunningMonolith] = {
    MonolithDefaults(enabled)
    val taxonomy =
      Option.when(enabled.contains(TaxonomyApi))(TaxonomyLauncher(TaxonomyApi.port, MonolithDefaults.taxonomyMgmtPort))
    val monolith = Monolith(enabled)

    for {
      // article-api's and myndla-api's migrations call taxonomy-api.
      _       <- taxonomy.fold(Success(()))(_.start())
      _       <- Try(monolith.mains.foreach((_, main) => main.props.throwIfFailedProps()))
      servers <- startAll(monolith.mains)
      gateway <- GatewayMain(
        GatewayRegistry(MonolithProps(), monolith.mains.map((app, main) => app -> main.componentRegistry), taxonomy)
      ).start(installShutdownHook = false)
    } yield {
      // The applications set this one after another as they were configured, and taxonomy-api's main sets it too.
      System.setProperty("APPLICATION_NAME", "monolith"): Unit
      val running = RunningMonolith(monolith, ("gateway" -> gateway) +: servers)
      if (installShutdownHook) {
        sys.addShutdownHook {
          logger.info("Got shutdown signal, stopping the monolith...")
          running.stop()
          LoggerContext.getContext(false).nn.stop()
        }: Unit
      }
      logger.info(
        s"Monolith started: ${servers.map((name, _) => s"$name on ${MonolithApp.values.find(_.name == name).map(_.port).getOrElse("?")}").mkString(", ")}${taxonomy.fold("")(_ => s", taxonomy-api on ${TaxonomyApi.port}")}, gateway on ${MonolithDefaults.gatewayPort}"
      )
      running
    }
  }

  private def startAll(
      mains: List[(MonolithApp, NdlaTapirMain[? <: TapirApplication[?]])]
  ): Try[List[(String, RunningServer)]] = {
    val pool               = Executors.newFixedThreadPool(Math.max(1, mains.size)).nn
    given ExecutionContext = ExecutionContext.fromExecutorService(pool)
    try {
      val started = Await.result(
        Future.sequence(
          mains.map((app, main) => Future(app.name -> Try(main.start(installShutdownHook = false)).flatten))
        ),
        Duration.Inf,
      )
      val failed = started.collect { case (name, Failure(ex)) =>
        name -> ex
      }
      if (failed.isEmpty) Success(
        started.collect { case (name, Success(server)) =>
          name -> server
        }
      )
      else {
        started.foreach {
          case (_, Success(server)) => server.stop()
          case _                    => ()
        }
        val ex = IllegalStateException(s"Could not start ${failed.map(_._1).mkString(", ")}")
        failed.foreach((_, cause) => ex.addSuppressed(cause))
        Failure(ex)
      }
    } finally
      pool.shutdown()
  }
}

/** The applications and servers of a started monolith. */
class RunningMonolith(val monolith: Monolith, servers: List[(String, RunningServer)]) extends StrictLogging {
  def stop(): Unit = servers.foreach { (name, server) =>
    logger.info(s"Stopping $name")
    server.stop()
  }

  /** Blocks until a server stops. Fails if it crashed, so the process exits instead of running without it. */
  def awaitTermination(): Try[Unit] = {
    val stopped = LinkedBlockingQueue[(String, Try[Unit])]()
    servers.foreach { (name, server) =>
      val watch: Runnable = () => stopped.put(name -> server.awaitTermination())
      val watcher         = new Thread(watch, s"monolith-watch-$name")
      watcher.setDaemon(true)
      watcher.start()
    }
    val (name, result) = stopped.take().nn
    result match {
      case Failure(ex) => Failure(IllegalStateException(s"$name stopped unexpectedly", ex))
      case Success(_)  => Success(())
    }
  }
}
