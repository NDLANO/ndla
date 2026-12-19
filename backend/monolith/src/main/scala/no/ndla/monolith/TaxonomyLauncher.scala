/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith

import com.typesafe.scalalogging.StrictLogging

import java.io.{File, InputStream}
import java.lang.reflect.InvocationTargetException
import java.net.URLClassLoader
import java.net.http.{HttpClient, HttpRequest, HttpResponse}
import java.net.URI
import java.nio.file.{Files, Path, Paths, StandardCopyOption}
import java.security.{DigestInputStream, MessageDigest}
import java.time.Duration
import java.util.HexFormat
import java.util.concurrent.atomic.AtomicReference
import java.util.jar.JarFile
import scala.jdk.CollectionConverters.*
import scala.util.Properties.propOrNone
import scala.util.{Failure, Success, Try, Using}

/** Runs taxonomy-api, a Spring Boot application, in this JVM.
  *
  * It gets a class loader of its own whose parent is the platform class loader, so it never sees the Scala
  * applications' classes, whose dependencies (Jackson, the Postgres driver, Hikari, log4j, Netty) come in other
  * versions than the ones Spring Boot pins.
  */
class TaxonomyLauncher(port: Int, managementPort: Int) extends StrictLogging {
  private val readinessUrl = URI.create(s"http://localhost:$managementPort/actuator/health/readiness")
  private val httpClient   = HttpClient.newBuilder().nn.connectTimeout(Duration.ofSeconds(2)).nn.build().nn

  /** Starts taxonomy-api and returns once it is ready. Spring's shutdown hook stops it with the JVM. */
  def start(): Try[Unit] = for {
    classpath <- TaxonomyLauncher.classpath
    _         <- runMain(classpath)
    _         <- awaitReady(Duration.ofMinutes(5).nn)
  } yield ()

  def readiness(): Either[String, String] = {
    val request = HttpRequest.newBuilder(readinessUrl).nn.timeout(Duration.ofSeconds(5)).nn.GET().nn.build().nn
    Try(httpClient.send(request, HttpResponse.BodyHandlers.ofString()).nn) match {
      case Success(response) if response.statusCode() == 200 => Right("taxonomy-api is ready")
      case Success(response)                                 => Left(s"taxonomy-api is not ready: ${response.body()}")
      case Failure(ex)                                       => Left(s"taxonomy-api is not ready: ${ex.getMessage}")
    }
  }

  private def runMain(classpath: Seq[Path]): Try[Unit] = {
    logger.info(s"Starting taxonomy-api on port $port (management port $managementPort)")
    val loader = new URLClassLoader(
      "taxonomy-api",
      classpath.map(path => path.toUri.nn.toURL: java.net.URL | Null).toArray,
      ClassLoader.getPlatformClassLoader,
    )
    val args           = Array(s"--server.port=$port", s"--taxonomy.management.port=$managementPort")
    val result         = AtomicReference[Try[Unit]](Success(()))
    val task: Runnable = () => {
      result.set(
        Try {
          val main = loader.loadClass(TaxonomyLauncher.MainClass).nn.getMethod("main", classOf[Array[String]]).nn
          main.invoke(null, args): Unit
        }.recoverWith { case ex: InvocationTargetException =>
          Failure(Option(ex.getCause).getOrElse(ex))
        }
      )
    }
    val thread = new Thread(task, "taxonomy-api-main")
    thread.setContextClassLoader(loader)
    thread.start()
    // Spring Boot's main returns once the application has started; its own threads keep it running.
    thread.join()
    result.get().nn
  }

  private def awaitReady(timeout: Duration): Try[Unit] = {
    val deadline = System.nanoTime() + timeout.toNanos
    @annotation.tailrec
    def loop(): Try[Unit] = readiness() match {
      case Right(_)                                     => Success(())
      case Left(reason) if System.nanoTime() > deadline => Failure(IllegalStateException(reason))
      case Left(_)                                      =>
        Thread.sleep(500)
        loop()
    }
    loop()
  }
}

object TaxonomyLauncher extends StrictLogging {
  private val MainClass = "no.ndla.taxonomy.TaxonomyApplication"

  /** Set by `./mill monolith.run` to taxonomy-api's run classpath. */
  val ClasspathProperty = "ndla.monolith.taxonomy.classpath"

  /** taxonomy-api's Spring Boot jar, embedded in the monolith's assembly. */
  private val EmbeddedJar = "/taxonomy-api.jar"

  /** taxonomy-api's classpath: from [[ClasspathProperty]], or unpacked from the jar embedded in the assembly. */
  def classpath: Try[Seq[Path]] = propOrNone(ClasspathProperty).filter(_.nonEmpty) match {
    case Some(entries) => Success(entries.split(File.pathSeparatorChar).toSeq.map(Paths.get(_).nn))
    case None          => Option(getClass.getResourceAsStream(EmbeddedJar)) match {
        case Some(stream) => Using(stream)(unpackBootJar).flatten
        case None         => Failure(
            IllegalStateException(
              s"taxonomy-api's classes were not found. Run the monolith with `./mill monolith.run` or from its assembly, or leave taxonomy-api out of ${MonolithApp.AppsKey}."
            )
          )
      }
  }

  /** Unpacks the classes and libraries of a Spring Boot jar into a directory keyed by the jar's hash, once. */
  private def unpackBootJar(stream: InputStream): Try[Seq[Path]] = Try {
    val tmpJar = Files.createTempFile("taxonomy-api", ".jar").nn
    val digest = MessageDigest.getInstance("SHA-256").nn
    Files.copy(DigestInputStream(stream, digest), tmpJar, StandardCopyOption.REPLACE_EXISTING): Unit
    val hash   = HexFormat.of().nn.formatHex(digest.digest()).nn.take(16)
    val target = Paths.get(System.getProperty("java.io.tmpdir"), s"ndla-monolith-taxonomy-$hash").nn
    val done   = target.resolve(".unpacked").nn

    if (!Files.exists(done)) {
      logger.info(s"Unpacking taxonomy-api to $target")
      Using.resource(JarFile(tmpJar.toFile)) { jar =>
        jar
          .entries()
          .nn
          .asScala
          .filterNot(_.isDirectory)
          .filter(_.getName.nn.startsWith("BOOT-INF/"))
          .foreach { entry =>
            val dest = target.resolve(entry.getName.nn.stripPrefix("BOOT-INF/")).nn
            Files.createDirectories(dest.getParent): Unit
            Using.resource(jar.getInputStream(entry).nn)(in =>
              Files.copy(in, dest, StandardCopyOption.REPLACE_EXISTING)
            ): Unit
          }
      }
      Files.createFile(done): Unit
    }
    Files.delete(tmpJar)

    // Spring Boot's own launcher puts the libraries on the classpath in the order of classpath.idx.
    val index = target.resolve("classpath.idx").nn
    val libs  =
      if (Files.exists(index)) Files
        .readAllLines(index)
        .nn
        .asScala
        .toList
        .map(_.trim.nn.stripPrefix("- ").stripPrefix("\"").stripSuffix("\"").stripPrefix("BOOT-INF/"))
        .filter(_.nonEmpty)
        .map(target.resolve(_).nn)
      else Using.resource(Files.list(target.resolve("lib")).nn)(_.iterator().nn.asScala.toList.sortBy(_.toString))
    target.resolve("classes").nn +: libs
  }
}
