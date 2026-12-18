/*
 * Part of NDLA validation
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.validation

import no.ndla.common.errors.ValidationMessage
import no.ndla.common.model.domain.ArticleType

object HeaderLinksValidator {
  val MaxHeaderLinks = 3

  def validateHeaderLinks(headerLinks: Option[Seq[Long]], articleType: ArticleType): Seq[ValidationMessage] = {
    val links = headerLinks.getOrElse(Seq.empty)
    if (links.isEmpty) Seq.empty
    else if (articleType != ArticleType.FrontpageArticle) Seq(
      ValidationMessage(
        "headerLinks",
        s"headerLinks can only be set when articleType is ${ArticleType.FrontpageArticle.entryName}",
      )
    )
    else {
      val tooMany = Option.when(links.size > MaxHeaderLinks)(
        ValidationMessage("headerLinks", s"headerLinks can contain at most $MaxHeaderLinks articles")
      )
      val duplicates = Option.when(links.distinct.size != links.size)(
        ValidationMessage("headerLinks", "headerLinks can not contain the same article more than once")
      )
      tooMany.toSeq ++ duplicates.toSeq
    }
  }
}
