/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith.adapters

import cats.implicits.*
import io.circe.{Decoder, Encoder}
import no.ndla.common.configuration.BaseProps
import no.ndla.common.model.api.LanguageCode
import no.ndla.common.model.api.search.MultiSearchResultDTO
import no.ndla.common.model.domain.Content
import no.ndla.common.model.domain.article.Article
import no.ndla.common.model.domain.concept.Concept
import no.ndla.common.model.domain.draft.Draft
import no.ndla.common.model.domain.learningpath.LearningPath
import no.ndla.language.Language.AllLanguages
import no.ndla.network.clients.SearchApiClient
import no.ndla.network.tapir.AllErrors
import no.ndla.network.tapir.auth.TokenUser
import no.ndla.searchapi.ComponentRegistry
import no.ndla.searchapi.model.api.InvalidIndexBodyException
import no.ndla.searchapi.model.domain.Sort
import no.ndla.searchapi.model.search.settings.SearchSettings
import sttp.model.Method

import scala.util.{Success, Try}

/** search-api's internal index endpoints (`/intern/{type}/...`), as its `InternController` handles them. */
class SearchApiInternEndpoints(search: => ComponentRegistry)(using props: BaseProps) {
  val target: InProcessTarget = InProcessTarget(props.SearchApiHost, search.errorHandling, search.errorHelpers)

  private def badType(method: String) = search
    .errorHelpers
    .badRequest(
      s"Bad type passed to $method, must be one of: '${search.articleIndexService.documentType}', '${search.draftIndexService.documentType}', '${search.learningPathIndexService.documentType}', '${search.draftConceptIndexService.documentType}'"
    )

  /** `POST intern/{name}/`. The endpoint parses the body as the type `name` names, so a mismatch is a bad body. */
  def index(name: String, document: Content): Try[Content] = target.call(Method.POST, s"/intern/$name/") {
    val s                                                         = search
    def wrongBody: Either[AllErrors, Content]                     = s.errorHandling.returnError(InvalidIndexBodyException()).asLeft
    def indexed(result: Try[Content]): Either[AllErrors, Content] =
      result.fold(ex => s.errorHandling.returnError(ex).asLeft, _.asRight)

    (name, document) match {
      case (s.articleIndexService.documentType, article: Article) =>
        indexed(s.articleIndexService.indexDocument(article))
      case (s.draftIndexService.documentType, draft: Draft)            => indexed(s.draftIndexService.indexDocument(draft))
      case (s.learningPathIndexService.documentType, lp: LearningPath) =>
        indexed(s.learningPathIndexService.indexDocument(lp))
      case (s.draftConceptIndexService.documentType, concept: Concept) =>
        indexed(s.draftConceptIndexService.indexDocument(concept))
      case (s.articleIndexService.documentType, _)      => wrongBody
      case (s.draftIndexService.documentType, _)        => wrongBody
      case (s.learningPathIndexService.documentType, _) => wrongBody
      case (s.draftConceptIndexService.documentType, _) => wrongBody
      case _                                            => badType("POST /:type/").asLeft
    }
  }

  /** `DELETE intern/{name}/{id}` */
  def delete(name: String, id: Long): Try[Unit] = target.callTry(Method.DELETE, s"/intern/$name/$id") {
    val s = search
    (
      name match {
        case s.articleIndexService.documentType      => s.articleIndexService.deleteDocument(id)
        case s.draftIndexService.documentType        => s.draftIndexService.deleteDocument(id)
        case s.learningPathIndexService.documentType => s.learningPathIndexService.deleteDocument(id)
        case s.draftConceptIndexService.documentType => s.draftConceptIndexService.deleteDocument(id)
        case _                                       => Success(())
      }
    ).map(_ => ())
  }

  /** `POST intern/reindex/{name}/{id}` */
  def reindex(name: String, id: String): Try[Content] = target.call(Method.POST, s"/intern/reindex/$name/$id") {
    val s                                                           = search
    def reindexed(result: Try[Content]): Either[AllErrors, Content] =
      result.fold(ex => s.errorHandling.returnError(ex).asLeft, _.asRight)

    id.toLongOption match {
      case None         => s.errorHelpers.badRequest(s"Invalid value for: path parameter id ($id)").asLeft
      case Some(longId) => name match {
          case s.articleIndexService.documentType      => reindexed(s.articleIndexService.reindexDocument(longId))
          case s.draftIndexService.documentType        => reindexed(s.draftIndexService.reindexDocument(longId))
          case s.learningPathIndexService.documentType => reindexed(s.learningPathIndexService.reindexDocument(longId))
          case s.draftConceptIndexService.documentType => reindexed(s.draftConceptIndexService.reindexDocument(longId))
          case _                                       => badType("POST /:type/:id").asLeft
        }
    }
  }
}

/** The common [[SearchApiClient]] that calls search-api in this JVM. */
class InProcessSearchApiClient(search: => ComponentRegistry)(using props: BaseProps) extends SearchApiClient {
  private lazy val intern = SearchApiInternEndpoints(search)

  override protected def postIndexDocument[D <: Content: {Decoder, Encoder}](
      name: String,
      document: D,
      user: Option[TokenUser],
  ): Try[D] = intern.index(name, document).map(_ => document)

  override def deleteDocument(id: Long, name: String): Long = {
    intern.delete(name, id): Unit
    id
  }

  /** The settings `SearchController` derives for a request with only `embed-resource` and `embed-id` set. */
  override protected def searchEmbedUsage(articleId: Long, user: TokenUser): Try[MultiSearchResultDTO] = {
    val s        = search
    val settings = SearchSettings(
      query = None,
      fallback = false,
      language = LanguageCode(AllLanguages).code,
      license = None,
      page = 1,
      pageSize = s.props.DefaultPageSize,
      sort = Sort.ByRelevanceDesc,
      withIdIn = List.empty,
      subjects = None,
      resourceTypes = List.empty,
      learningResourceTypes = List.empty,
      supportedLanguages = List.empty,
      relevanceIds = List.empty,
      grepCodes = List.empty,
      traits = List.empty,
      shouldScroll = false,
      filterByNoResourceType = false,
      aggregatePaths = List.empty,
      embedResource = List("content-link", "related-content"),
      embedId = Some(s"$articleId"),
      availability = List.empty,
      articleTypes = List.empty,
      filterInactive = false,
      resultTypes = Some(List.empty),
      nodeTypeFilter = List.empty,
      tags = List.empty,
    )
    intern
      .target
      .callTry(Method.GET, s"/search-api/v1/search/?embed-resource=content-link,related-content&embed-id=$articleId") {
        s.multiSearchService.matchingQuery(settings).map(s.searchConverterService.toApiMultiSearchResult)
      }
  }

  override def convertGrepCodes(grepCodes: Seq[String], user: TokenUser): Try[Map[String, String]] = {
    val codes = grepCodes.mkString(",")
    intern
      .target
      .callTry(Method.GET, s"/search-api/v1/search/grep/replacements?codes=$codes") {
        search.grepSearchService.getReplacements(grepCodes.toList)
      }
  }
}

/** learningpath-api's search-api client that calls search-api in this JVM. */
class InProcessLearningpathSearchApiClient(search: => ComponentRegistry)(using props: BaseProps)
    extends no.ndla.learningpathapi.integration.SearchApiClient {
  private lazy val intern = SearchApiInternEndpoints(search)

  override def deleteLearningPathDocument(id: Long, user: Option[TokenUser]): Try[?] = intern.delete("learningpath", id)

  override protected def postLearningPathDocument(document: LearningPath, user: Option[TokenUser]): Try[?] = intern
    .index("learningpath", document)
}

/** myndla-api's search-api client that calls search-api in this JVM. */
class InProcessMyndlaSearchApiClient(search: => ComponentRegistry)(using props: BaseProps)
    extends no.ndla.myndlaapi.integration.SearchApiClient {
  private lazy val intern = SearchApiInternEndpoints(search)

  override protected def reindex(id: String, documentType: String): Try[Unit] = intern
    .reindex(documentType, id)
    .map(_ => ())
}
