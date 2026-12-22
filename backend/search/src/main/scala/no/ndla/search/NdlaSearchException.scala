/*
 * Part of NDLA search
 * Copyright (C) 2022 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.search

import com.sksamuel.elastic4s.RequestFailure

case class NdlaSearchException[T](
    message: String,
    rf: Option[RequestFailure] = None,
    ex: Option[Throwable] = None,
    request: Option[T] = None,
) extends RuntimeException(message) {
  def isInvalidSearchContext: Boolean = rf.exists(
    _.error
      .rootCause
      .exists { cause =>
        cause.`type` == "search_context_missing_exception" || cause.reason == "Cannot parse scroll id" ||
        // Elasticsearch rejects scroll ids it can't parse, like `1m` or `true`, with this error for the anonymous user
        (cause.`type` == "security_exception" && cause.reason.contains("[indices:data/read/scroll]"))
      }
  )
}

object NdlaSearchException {
  def apply[T](request: T, rf: RequestFailure): NdlaSearchException[T] = {
    val rstr = request.toString.slice(0, 1000)
    val msg  = s"""Got error from elasticsearch:
        |  Status: ${rf.status}
        |  Error: ${rf.error}
        |  Caused by request: $rstr
        |""".stripMargin

    new NdlaSearchException(msg, Some(rf))
  }

  def apply[T](msg: String, ex: Throwable): NdlaSearchException[T] = {
    new NdlaSearchException(msg, ex = Some(ex))
  }
}
