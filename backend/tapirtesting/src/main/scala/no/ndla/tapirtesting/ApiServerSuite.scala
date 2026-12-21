/*
 * Part of NDLA tapirtesting
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.tapirtesting

import no.ndla.network.tapir.NdlaTapirMain
import no.ndla.scalatestsuite.UnitTestSuite

import java.util.concurrent.Executors
import scala.concurrent.{ExecutionContext, Future}
import scala.util.{Failure, Success}

trait ApiServerSuite {
  this: UnitTestSuite =>

  /** Starts `main` in the background and waits until it is ready. It first waits for main's own server to listen,
    * because the health check alone can be answered by another suite's server that took the port in the meantime.
    */
  def startServer(main: NdlaTapirMain[?]): Unit = {
    val name = main.props.ApplicationName
    val run  =
      Future(main.run(Array.empty))(using ExecutionContext.fromExecutorService(Executors.newSingleThreadExecutor))
    blockUntil(() => run.isCompleted || main.serverBinding.isDefined)
    run
      .value
      .map(_.flatten)
      .foreach {
        case Failure(ex) => fail(s"$name failed to start on port ${main.props.ApplicationPort}", ex)
        case Success(_)  => fail(s"$name stopped before it was ready")
      }
    blockUntilHealthy(s"http://localhost:${main.props.ApplicationPort}/health/readiness")
  }
}
