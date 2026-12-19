/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith.adapters

import no.ndla.articleapi.ComponentRegistry
import no.ndla.common.auth.Permission.ARTICLE_API_WRITE
import no.ndla.common.model.domain.article.{Article, PartialPublishArticleDTO, PartialPublishArticlesBulkDTO}
import no.ndla.draftapi.Props
import no.ndla.draftapi.integration.ArticleApiClient
import no.ndla.draftapi.model.api.ContentIdDTO
import no.ndla.draftapi.service.ConverterService
import no.ndla.language.Language.AllLanguages
import no.ndla.network.tapir.auth.TokenUser
import sttp.model.Method

import scala.util.Try

/** draft-api's [[ArticleApiClient]] that calls article-api's internal endpoints in this JVM. */
class InProcessArticleApiClient(article: => ComponentRegistry)(using props: Props, converterService: ConverterService)
    extends ArticleApiClient {
  private lazy val target = InProcessTarget(props.ArticleApiHost, article.errorHandling, article.errorHelpers)

  override def partialPublishArticle(id: Long, partial: PartialPublishArticleDTO, user: TokenUser): Try[Long] = target
    .call(Method.PATCH, s"/intern/partial-publish/$id") {
      for {
        _       <- target.requirePermission(user, ARTICLE_API_WRITE)
        updated <- target.fromTry(
          article
            .dbUtility
            .rollbackOnFailure(session =>
              article.writeService.partialUpdate(id, partial, AllLanguages, fallback = false, isInBulk = false)(session)
            )
        )
      } yield updated.id
    }

  override protected def postArticle(
      id: Long,
      toUpdate: Article,
      useSoftValidation: Boolean,
      user: TokenUser,
  ): Try[Article] = target.call(
    Method.POST,
    s"/intern/article/$id?use-import-validation=false&use-soft-validation=$useSoftValidation",
  ) {
    for {
      _       <- target.requirePermission(user, ARTICLE_API_WRITE)
      updated <- target.fromTry(
        article
          .dbUtility
          .rollbackOnFailure(session =>
            article
              .writeService
              .updateArticle(
                toUpdate.copy(id = Some(id)),
                useImportValidation = false,
                useSoftValidation = useSoftValidation,
                skipValidation = false,
              )(session)
          )
      )
    } yield updated
  }

  override protected def postUnpublishArticle(id: Long, user: TokenUser): Try[ContentIdDTO] =
    target.call(Method.POST, s"/intern/article/$id/unpublish/") {
      for {
        _           <- target.requirePermission(user, ARTICLE_API_WRITE)
        unpublished <- target.fromTry(article.writeService.unpublishArticle(id, None))
      } yield ContentIdDTO(unpublished.id)
    }

  override def deleteArticle(id: Long, user: TokenUser): Try[ContentIdDTO] =
    target.call(Method.DELETE, s"/intern/article/$id/") {
      for {
        _       <- target.requirePermission(user, ARTICLE_API_WRITE)
        deleted <- target.fromTry(article.writeService.deleteArticle(id, None))
      } yield ContentIdDTO(deleted.id)
    }

  override protected def postValidateArticle(
      toValidate: Article,
      importValidate: Boolean,
      user: Option[TokenUser],
  ): Try[Article] = target.callTry(Method.POST, s"/intern/validate/article?import_validate=$importValidate") {
    article
      .dbUtility
      .readOnly(session =>
        article.contentValidator.validateArticle(toValidate, isImported = importValidate)(using session)
      )
  }

  override def bulkPartialPublishArticles(ids: Map[Long, PartialPublishArticleDTO], user: TokenUser): Try[Unit] = target
    .call(Method.PATCH, "/intern/partial-publish") {
      for {
        _ <- target.requirePermission(user, ARTICLE_API_WRITE)
        _ <- target.fromTry(article.writeService.partialUpdateBulk(PartialPublishArticlesBulkDTO(idTo = ids)))
      } yield ()
    }
}
