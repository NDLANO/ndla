/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith.adapters

import io.circe.Decoder
import no.ndla.articleapi.ComponentRegistry as ArticleRegistry
import no.ndla.articleapi.controller.ArticleErrorHelpers.ArticleGoneException
import no.ndla.articleapi.model.NotFoundException as ArticleNotFoundException
import no.ndla.common.implicits.toTry
import no.ndla.common.model.domain.article.Article
import no.ndla.common.model.domain.concept.Concept
import no.ndla.common.model.domain.draft.Draft
import no.ndla.common.model.domain.learningpath.LearningPath
import no.ndla.conceptapi.ComponentRegistry as ConceptRegistry
import no.ndla.conceptapi.model.api.NotFoundException as ConceptNotFoundException
import no.ndla.draftapi.ComponentRegistry as DraftRegistry
import no.ndla.draftapi.model.api.NotFoundException as DraftNotFoundException
import no.ndla.learningpathapi.ComponentRegistry as LearningpathRegistry
import no.ndla.searchapi.Props
import no.ndla.searchapi.integration.{ArticleApiClient, DraftApiClient, DraftConceptApiClient, LearningPathApiClient}
import no.ndla.searchapi.model.domain.DomainDumpResults
import sttp.model.Method

import scala.util.Try

/** search-api's article dump client, reading article-api's `intern/dump/article` endpoints in this JVM. */
class InProcessArticleDumpClient(article: => ArticleRegistry)(using props: Props) extends ArticleApiClient {
  private lazy val target = InProcessTarget(props.ArticleApiHost, article.errorHandling, article.errorHelpers)

  override protected def source: String = "article-api (in-process)"

  override protected def fetchSingle(id: Long)(implicit d: Decoder[Article]): Try[Article] = target.callTry(
    Method.GET,
    s"/intern/dump/article/$id",
  ) {
    article
      .dbUtility
      .readOnly(session =>
        article
          .articleRepository
          .withId(id)(using session)
          .flatMap(_.toTry(ArticleNotFoundException(s"Article with ID $id was not found")))
          .flatMap(_.article.toTry(ArticleGoneException(s"Article data for ID $id was missing")))
      )
  }

  override protected def fetchChunk(page: Int, pageSize: Int)(implicit
      d: Decoder[Article]
  ): Try[DomainDumpResults[Article]] = target
    .callTry(Method.GET, s"/intern/dump/article?page=$page&page-size=$pageSize") {
      article.readService.getArticleDomainDump(page, pageSize)
    }
    .map(dump => DomainDumpResults(dump.totalCount, dump.page, dump.pageSize, dump.results))
}

/** search-api's draft dump client, reading draft-api's `intern/dump/article` endpoints in this JVM. */
class InProcessDraftDumpClient(draft: => DraftRegistry)(using props: Props) extends DraftApiClient {
  private lazy val target = InProcessTarget(props.DraftApiHost, draft.errorHandling, draft.errorHelpers)

  override protected def source: String = "draft-api (in-process)"

  override protected def fetchSingle(id: Long)(implicit d: Decoder[Draft]): Try[Draft] = target.callTry(
    Method.GET,
    s"/intern/dump/article/$id",
  ) {
    draft
      .dbUtility
      .readOnly(session =>
        draft
          .draftRepository
          .withId(id)(using session)
          .flatMap(_.toTry(DraftNotFoundException(s"Could not find draft with id: '$id")))
      )
  }

  override protected def fetchChunk(page: Int, pageSize: Int)(implicit
      d: Decoder[Draft]
  ): Try[DomainDumpResults[Draft]] = target
    .callTry(Method.GET, s"/intern/dump/article?page=$page&page-size=$pageSize") {
      draft.readService.getArticleDomainDump(page, pageSize)
    }
    .map(dump => DomainDumpResults(dump.totalCount, dump.page, dump.pageSize, dump.results))
}

/** search-api's draft concept dump client, reading concept-api's `intern/dump/draft-concept` endpoints in this JVM. */
class InProcessDraftConceptDumpClient(concept: => ConceptRegistry)(using props: Props) extends DraftConceptApiClient {
  private lazy val target = InProcessTarget(props.ConceptApiHost, concept.errorHandling, concept.errorHelpers)

  override protected def source: String = "concept-api (in-process)"

  override protected def fetchSingle(id: Long)(implicit d: Decoder[Concept]): Try[Concept] =
    target.callTry(Method.GET, s"/intern/dump/draft-concept/$id") {
      concept
        .draftConceptRepository
        .withId(id)
        .flatMap(_.toTry(ConceptNotFoundException(s"Could not find draft concept with id '$id'")))
    }

  override protected def fetchChunk(page: Int, pageSize: Int)(implicit
      d: Decoder[Concept]
  ): Try[DomainDumpResults[Concept]] = target
    .callTry(Method.GET, s"/intern/dump/draft-concept?page=$page&page-size=$pageSize") {
      concept.readService.getDraftConceptDomainDump(page, pageSize)
    }
    .map(dump => DomainDumpResults(dump.totalCount, dump.page, dump.pageSize, dump.results))
}

/** search-api's learningpath dump client, reading learningpath-api's `intern/dump/learningpath` endpoints in this JVM.
  */
class InProcessLearningPathDumpClient(learningpath: => LearningpathRegistry)(using props: Props)
    extends LearningPathApiClient {
  private lazy val target =
    InProcessTarget(props.LearningpathApiHost, learningpath.errorHandling, learningpath.errorHelpers)

  override protected def source: String = "learningpath-api (in-process)"

  override protected def fetchSingle(id: Long)(implicit d: Decoder[LearningPath]): Try[LearningPath] =
    target.call(Method.GET, s"/intern/dump/learningpath/$id") {
      target
        .fromTry(learningpath.learningPathRepository.withId(id))
        .flatMap {
          case Some(value) => Right(value)
          case None        => Left(learningpath.errorHelpers.notFound)
        }
    }

  override protected def fetchChunk(page: Int, pageSize: Int)(implicit
      d: Decoder[LearningPath]
  ): Try[DomainDumpResults[LearningPath]] = target
    .callTry(Method.GET, s"/intern/dump/learningpath?page=$page&page-size=$pageSize&only-published=false") {
      learningpath.readService.getLearningPathDomainDump(page, pageSize, onlyIncludePublished = false)
    }
    .map(dump => DomainDumpResults(dump.totalCount, dump.page, dump.pageSize, dump.results))
}
