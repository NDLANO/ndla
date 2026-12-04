/*
 * Part of NDLA draft-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.draftapi.db.migration

import no.ndla.draftapi.db.HtmlMigration
import org.jsoup.nodes.Element

class V90__ConvertGrid2x2To2Columns extends HtmlMigration {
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
