/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith

import no.ndla.common.auth.Permission
import no.ndla.common.configuration.BaseProps
import no.ndla.scalatestsuite.UnitTestSuite

class MonolithAppTest extends UnitTestSuite {
  given props: BaseProps = new BaseProps {
    override def ApplicationName: String          = "monolith-test"
    override def ApplicationPort: Int             = 1
    override val ndlaAuth0Scopes: Seq[Permission] = Seq.empty
  }

  override def afterEach(): Unit = {
    System.clearProperty(MonolithApp.AppsKey): Unit
    super.afterEach()
  }

  test("That every application runs when none are listed") {
    MonolithApp.enabled.get should be(MonolithApp.values.toSet)
  }

  test("That only the listed applications run") {
    System.setProperty(MonolithApp.AppsKey, " article-api,draft-api , taxonomy-api"): Unit
    MonolithApp.enabled.get should be(Set(MonolithApp.ArticleApi, MonolithApp.DraftApi, MonolithApp.TaxonomyApi))
  }

  test("That unknown applications are refused") {
    System.setProperty(MonolithApp.AppsKey, "article-api,artikkel-api"): Unit
    MonolithApp.enabled.isFailure should be(true)
  }

  test("That an application's properties are scoped by its name") {
    MonolithApp.LearningpathApi.scope should be("LEARNINGPATH_API__")
    MonolithApp.LearningpathApi.hostKey should be("LEARNINGPATH_API_HOST")
    MonolithApp.OembedProxy.scope should be("OEMBED_PROXY__")
  }

  test("That an application's scope matches the one its properties read") {
    val articleProps = new _root_.no.ndla.articleapi.ArticleApiProperties
    articleProps.propScope should be(MonolithApp.ArticleApi.scope)
  }
}
