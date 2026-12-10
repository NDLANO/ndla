/*
 * Part of NDLA validation
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.validation

import no.ndla.common.model.domain.{ArticleContent, ArticleType, PageTemplate}
import no.ndla.validation.PageTemplateValidator.{landingPageEmbeds, validateLandingPageEmbeds, validatePageTemplate}

class PageTemplateValidatorTest extends UnitSuite {

  test("That a page template is allowed on frontpage articles") {
    validatePageTemplate(Some(PageTemplate.Landing), ArticleType.FrontpageArticle) should be(None)
  }

  test("That a page template is rejected on other article types") {
    validatePageTemplate(Some(PageTemplate.Landing), ArticleType.Standard).map(_.field) should be(Some("pageTemplate"))
    validatePageTemplate(Some(PageTemplate.Landing), ArticleType.TopicArticle).map(_.field) should
      be(Some("pageTemplate"))
  }

  test("That no page template is always valid") {
    ArticleType.values.foreach(articleType => validatePageTemplate(None, articleType) should be(None))
  }

  private def contentWith(resource: String) =
    Seq(ArticleContent(s"""<section><ndlaembed data-resource="$resource"></ndlaembed></section>""", "nb"))

  test("That landing page blocks are only allowed with the landing page template") {
    landingPageEmbeds.foreach { embedType =>
      val content = contentWith(embedType.toString)
      validateLandingPageEmbeds(Some(PageTemplate.Landing), content) should be(Seq.empty)
      validateLandingPageEmbeds(None, content).map(_.field) should be(Seq("content"))
      validateLandingPageEmbeds(None, content).map(_.field) should be(Seq("content"))
    }
  }

  test("That other embeds are allowed with any page template") {
    validateLandingPageEmbeds(None, contentWith("image")) should be(Seq.empty)
  }
}
