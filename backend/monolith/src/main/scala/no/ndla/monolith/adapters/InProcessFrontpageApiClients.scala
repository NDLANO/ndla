/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith.adapters

import no.ndla.common.configuration.BaseProps
import no.ndla.common.model.api.FrontPageDTO
import no.ndla.common.model.domain.frontpage.SubjectPage
import no.ndla.frontpageapi.ComponentRegistry
import no.ndla.network.clients.FrontpageApiClient
import no.ndla.articleapi.integration.FrontpageApiClient as ArticleFrontpageApiClient
import sttp.model.Method

import scala.util.Try

/** [[FrontpageApiClient]] that calls frontpage-api in this JVM. */
class InProcessFrontpageApiClient(frontpage: => ComponentRegistry)(using props: BaseProps) extends FrontpageApiClient {
  private lazy val target = InProcessTarget(props.FrontpageApiHost, frontpage.errorHandling, frontpage.errorHelpers)

  override def getSubjectPage(id: Long): Try[SubjectPage] =
    target.callTry(Method.GET, s"/intern/dump/subjectpage/$id")(frontpage.readService.domainSubjectPage(id))
}

/** article-api's [[ArticleFrontpageApiClient]] that calls frontpage-api in this JVM. */
class InProcessArticleFrontpageApiClient(frontpage: => ComponentRegistry)(using props: BaseProps)
    extends ArticleFrontpageApiClient {
  private lazy val target = InProcessTarget(props.FrontpageApiHost, frontpage.errorHandling, frontpage.errorHelpers)

  override def getFrontpage: Try[FrontPageDTO] =
    target.callTry(Method.GET, "/frontpage-api/v1/frontpage")(frontpage.readService.getFrontPage)
}
