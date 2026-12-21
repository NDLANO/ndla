/*
 * Part of NDLA network
 * Copyright (C) 2025 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.network.tapir

import io.prometheus.metrics.model.snapshots.CounterSnapshot
import io.prometheus.metrics.model.snapshots.CounterSnapshot.CounterDataPointSnapshot
import no.ndla.common.Clock
import no.ndla.common.auth.Permission
import no.ndla.common.configuration.BaseProps
import no.ndla.network.tapir.TapirUtil.errorOutputsFor
import no.ndla.scalatestsuite.UnitTestSuite
import no.ndla.tapirtesting.TapirControllerTest
import sttp.client4.*
import sttp.client4.quick.RichRequest
import sttp.tapir.*
import sttp.tapir.server.ServerEndpoint

import scala.concurrent.duration.DurationInt
import scala.jdk.CollectionConverters.*
import scala.util.Try

class RoutesTestController(using errorHandling: ErrorHandling) extends TapirController {
  override val prefix: EndpointInput[Unit]               = "routes"
  override val endpoints: List[ServerEndpoint[Any, Eff]] = List(abortRequestTestEndpoint)

  private def abortRequestTestEndpoint: ServerEndpoint[Any, Eff] = endpoint
    .get
    .in("aborted-request")
    .out(stringBody)
    .errorOut(errorOutputsFor(500))
    .serverLogicPure { _ =>
      Thread.sleep(5000)
      Right("Yippee!")
    }
}

class NdlaServerTest extends UnitTestSuite, TapirControllerTest {
  override implicit lazy val props: BaseProps = new BaseProps {
    override def ApplicationPort: Int             = findFreePort
    override def ApplicationName: String          = "NdlaServerTest"
    override val ndlaAuth0Scopes: Seq[Permission] = Seq.empty
  }
  override implicit lazy val clock: Clock                 = mock[Clock]
  override implicit lazy val errorHelpers: ErrorHelpers   = new ErrorHelpers
  override implicit lazy val errorHandling: ErrorHandling = new ErrorHandling() {
    override def handleErrors: PartialFunction[Throwable, AllErrors] = PartialFunction.empty
  }
  override val controller: RoutesTestController              = new RoutesTestController
  override implicit lazy val services: List[TapirController] = List(controller)
  override implicit lazy val ndlaServer: NdlaServer          = new NdlaServer

  def req: PartialRequest[Array[Byte]] = basicRequest.response(asByteArrayAlways)

  private def getTapirRequestCounterDataPoints: Seq[CounterDataPointSnapshot] = NdlaPrometheusRegistry
    .registry
    .scrape()
    .nn
    .iterator()
    .nn
    .asScala
    .find(_.getMetadata.nn.getPrometheusName == "tapir_request") match {
    case Some(cs: CounterSnapshot) => cs.getDataPoints.nn.asScala.toSeq
    case _                         => fail("Could not find tapir_request counter in Prometheus registry")
  }

  // The registry is shared by every suite in the JVM, so only look at this endpoint's requests
  private def abortedRequestDataPoints: Seq[CounterDataPointSnapshot] =
    getTapirRequestCounterDataPoints.filter(_.getLabels.nn.get("path") == "/routes/aborted-request")

  test("that aborting the request only increases the 499 error code metric") {
    Try(req.get(uri"http://localhost:$serverPort/routes/aborted-request").readTimeout(500.millis).send())
      .failed
      .failIfFailure

    blockUntil(() => abortedRequestDataPoints.nonEmpty)

    inside(abortedRequestDataPoints) { case Seq(dataPoint) =>
      dataPoint.getLabels.nn.get("status") should be("499")
      dataPoint.getValue should be(1.0d)
    }
  }
}
