/*
 * Part of NDLA validation
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.validation

import no.ndla.common.model.domain.{ArticleType, PageTemplate}
import no.ndla.validation.PageTemplateValidator.validatePageTemplate

class PageTemplateValidatorTest extends UnitSuite {

  test("That a page template is allowed on frontpage articles") {
    validatePageTemplate(Some(PageTemplate.Landing), ArticleType.FrontpageArticle) should be(None)
    validatePageTemplate(Some(PageTemplate.Article), ArticleType.FrontpageArticle) should be(None)
  }

  test("That a page template is rejected on other article types") {
    validatePageTemplate(Some(PageTemplate.Landing), ArticleType.Standard).map(_.field) should be(Some("pageTemplate"))
    validatePageTemplate(Some(PageTemplate.Article), ArticleType.TopicArticle).map(_.field) should
      be(Some("pageTemplate"))
  }

  test("That no page template is always valid") {
    ArticleType.values.foreach(articleType => validatePageTemplate(None, articleType) should be(None))
  }
}
