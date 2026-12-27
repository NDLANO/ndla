/*
 * Part of NDLA validation
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.validation

import no.ndla.common.model.domain.ArticleType
import no.ndla.validation.HeaderLinksValidator.validateHeaderLinks

class HeaderLinksValidatorTest extends UnitSuite {

  test("That up to three header links are allowed on frontpage articles") {
    validateHeaderLinks(Some(Seq(1L, 2L, 3L)), ArticleType.FrontpageArticle) should be(Seq.empty)
  }

  test("That header links are rejected on other article types") {
    validateHeaderLinks(Some(Seq(1L)), ArticleType.Standard).map(_.field) should be(Seq("headerLinks"))
    validateHeaderLinks(Some(Seq(1L)), ArticleType.TopicArticle).map(_.field) should be(Seq("headerLinks"))
  }

  test("That more than three header links are rejected") {
    validateHeaderLinks(Some(Seq(1L, 2L, 3L, 4L)), ArticleType.FrontpageArticle).map(_.field) should
      be(Seq("headerLinks"))
  }

  test("That the same article can not be linked twice") {
    validateHeaderLinks(Some(Seq(1L, 1L)), ArticleType.FrontpageArticle).map(_.field) should be(Seq("headerLinks"))
  }

  test("That no header links are always valid") {
    ArticleType
      .values
      .foreach { articleType =>
        validateHeaderLinks(None, articleType) should be(Seq.empty)
        validateHeaderLinks(Some(Seq.empty), articleType) should be(Seq.empty)
      }
  }
}
