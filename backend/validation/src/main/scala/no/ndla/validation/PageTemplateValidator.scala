/*
 * Part of NDLA validation
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.validation

import no.ndla.common.configuration.Constants.EmbedTagName
import no.ndla.common.errors.ValidationMessage
import no.ndla.common.implicits.toOption
import no.ndla.common.model.{EmbedType, TagAttribute}
import no.ndla.common.model.domain.{ArticleContent, ArticleType, PageTemplate}

import scala.jdk.CollectionConverters.*

object PageTemplateValidator {
  val landingPageEmbeds: Seq[EmbedType] = Seq(
    EmbedType.PageTeaser,
    EmbedType.GoalsSection,
    EmbedType.QuoteSection,
    EmbedType.CallToAction,
    EmbedType.ContactSection,
    EmbedType.NewsletterLinks,
  )

  def validatePageTemplate(pageTemplate: Option[PageTemplate], articleType: ArticleType): Option[ValidationMessage] =
    pageTemplate match {
      case Some(_) if articleType != ArticleType.FrontpageArticle =>
        Some(
          ValidationMessage(
            "pageTemplate",
            s"pageTemplate can only be set when articleType is ${ArticleType.FrontpageArticle.entryName}",
          )
        )
      case _ => None
    }

  def validateLandingPageEmbeds(
      pageTemplate: Option[PageTemplate],
      content: Seq[ArticleContent],
  ): Seq[ValidationMessage] =
    if (pageTemplate.contains(PageTemplate.Landing)) Seq.empty
    else content.flatMap { articleContent =>
      val usedResources = HtmlTagRules
        .stringToJsoupDocument(articleContent.content)
        .flatMap(_.select(EmbedTagName).toOption)
        .toSeq
        .flatMap(_.asScala.flatMap(_.toOption))
        .flatMap(_.attr(TagAttribute.DataResource.toString).toOption)
        .toSet
      landingPageEmbeds
        .filter(embedType => usedResources.contains(embedType.toString))
        .map(embedType =>
          ValidationMessage(
            "content",
            s"$embedType in '${articleContent.language}' needs the ${PageTemplate.Landing.entryName} page template",
          )
        )
    }
}
