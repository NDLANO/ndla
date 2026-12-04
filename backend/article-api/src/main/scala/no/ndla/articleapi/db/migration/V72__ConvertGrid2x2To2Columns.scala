/*
 * Part of NDLA article-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.articleapi.db.migration

import no.ndla.articleapi.db.HtmlMigration
import org.jsoup.nodes.Element

class V72__ConvertGrid2x2To2Columns extends HtmlMigration {
  override def convertHtml(doc: Element, language: String): Element = {
    doc
      .select("div[data-type='grid'][data-columns='2x2']")
      .nn
      .forEach(grid => {
        val _ = grid.nn.attr("data-columns", "2")
      })
    doc
  }
}
