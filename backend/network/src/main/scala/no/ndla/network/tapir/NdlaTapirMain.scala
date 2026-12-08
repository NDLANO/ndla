/*
 * Part of NDLA network
 * Copyright (C) 2023 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.network.tapir

import com.typesafe.scalalogging.StrictLogging
import no.ndla.common.Environment.setPropsFromEnv
import no.ndla.common.configuration.BaseProps
import no.ndla.common.implicits.toOption
import no.ndla.common.job.StandaloneJob
import org.apache.logging.log4j.core.LoggerContext
import org.apache.logging.log4j.jul.Log4jBridgeHandler
import sttp.tapir.server.netty.sync.NettySyncServerBinding

import java.util.concurrent.CountDownLatch
import java.util.concurrent.atomic.AtomicReference
import scala.concurrent.Future
import scala.io.Source
import scala.util.{Failure, Success, Try}

trait NdlaTapirMain[T <: TapirApplication[?]] extends StrictLogging {
  val props: BaseProps
  val componentRegistry: T
  def warmup(): Unit

  /** Runs before the server is started, and before a standalone job is run */
  def beforeStart(): Unit

  var serverBinding: Option[NettySyncServerBinding] = None

  private def logCopyrightHeader(): Unit = {
    if (!props.DisableLicense) {
      getClass
        .getResourceAsStream("/log-license.txt")
        .toOption
        .foreach(stream => logger.info(Source.fromInputStream(stream).mkString))
    }
  }

  def startServerAndWait(name: String, port: Int)(onStartup: NettySyncServerBinding => Unit): Unit = componentRegistry
    .ndlaServer
    .startServerAndWait(name, port)(onStartup)

  private def performWarmup(): Unit =
    if (!props.disableWarmup) {
      import scala.concurrent.ExecutionContext.Implicits.global
      Future {
        // Since we don't really have a good way to check whether server is ready lets just wait a bit
        Thread.sleep(500)
        val warmupStart = System.currentTimeMillis()
        logger.info("Starting warmup procedure...")

        warmup()

        val warmupTime = System.currentTimeMillis() - warmupStart
        logger.info(s"Warmup procedure finished in ${warmupTime}ms.")
      }.onComplete { result =>
        result.failed.foreach(ex => logger.error("Warmup procedure failed, marking service as running anyway", ex))
        componentRegistry.healthController.setRunning()
      }
    } else {
      componentRegistry.healthController.setRunning()
    }

  private def setupShutdownHook(): Unit = sys.addShutdownHook {
    this.serverBinding match {
      case Some(server) =>
        logger.info("Got shutdown signal, stopping server gracefully...")
        server.stop()
      case None => logger.error("Got shutdown signal, but no server is running, this seems weird.")
    }
    shutdownLogger()
  }: Unit

  /** We require shutting down logger context manually since we implement our own shutdown hook that logs for longer
    * than the default logger shutdown handler will allow
    */
  private def shutdownLogger(): Unit = {
    LoggerContext.getContext(false).toOption.foreach(_.stop())
  }

  private def runServer(): Try[Unit] = {
    logCopyrightHeader()

    if (props.Environment != "local") {
      setupShutdownHook()
    }

    val serverStartedLatch = new CountDownLatch(1)
    val serverFailure      = new AtomicReference[Option[Throwable]](None)

    val serverTask: Runnable = () => {
      Try {
        startServerAndWait(props.ApplicationName, props.ApplicationPort) { binding =>
          this.serverBinding = Some(binding)
          serverStartedLatch.countDown()
        }
      }.failed.foreach(ex => serverFailure.set(Some(ex)))
      serverStartedLatch.countDown()
    }
    val serverThread = new Thread(serverTask, "netty-server")
    serverThread.start()

    serverStartedLatch.await()
    serverFailure.get().toOption.flatten match {
      case Some(ex) => return Failure(ex)
      case None     => ()
    }

    beforeStart()
    performWarmup()

    serverThread.join()
    serverFailure.get().toOption.flatten match {
      case Some(ex) => Failure(ex)
      case None     => Success(())
    }
  }

  def run(args: Array[String]): Try[Unit] = {
    setPropsFromEnv()
    Log4jBridgeHandler.install(true, null, true)
    if (args.contains("--generate-openapi")) {
      componentRegistry.swagger.saveSwagger()
    } else {
      props.throwIfFailedProps()
      StandaloneJob
        .select(componentRegistry.standaloneJobs)
        .flatMap {
          case Some(job) => job.run(setup = beforeStart())
          case None      => runServer()
        }
    }
  }
}
