/*
 * Part of NDLA draft-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.draftapi.db.migration

import no.ndla.draftapi.{TestEnvironment, UnitSuite}

class V90__ConvertGrid2x2To2ColumnsTest extends UnitSuite with TestEnvironment {
  val migration = new V90__ConvertGrid2x2To2Columns

  test("That data-columns 2x2 is converted to 2 on grid") {
    val oldHtml = """<div data-type="grid" data-columns="2x2" data-border="lightBlue">
        |  <div data-type="grid-cell">Content 1</div>
        |  <div data-type="grid-cell">Content 2</div>
        |  <div data-type="grid-cell">Content 3</div>
        |  <div data-type="grid-cell">Content 4</div>
        |</div>""".stripMargin
    val newHtml = """<div data-type="grid" data-columns="2" data-border="lightBlue">
        |  <div data-type="grid-cell">Content 1</div>
        |  <div data-type="grid-cell">Content 2</div>
        |  <div data-type="grid-cell">Content 3</div>
        |  <div data-type="grid-cell">Content 4</div>
        |</div>""".stripMargin

    migration.convertContent(oldHtml, "nb") should be(newHtml)
  }

  test("That grids with other column values are left untouched") {
    val html = """<div data-type="grid" data-columns="4">
        |  <div data-type="grid-cell">Content 1</div>
        |</div>
        |<div data-type="other" data-columns="2x2"></div>""".stripMargin

    migration.convertContent(html, "nb") should be(html)
  }
}
