/*
 * Part of NDLA validation
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.validation

import no.ndla.common.errors.ValidationMessage
import no.ndla.common.model.domain.{ArticleType, PageTemplate}

object PageTemplateValidator {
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
}
