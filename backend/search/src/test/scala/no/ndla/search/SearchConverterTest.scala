/*
 * Part of NDLA search
 * Copyright (C) 2023 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.search

import no.ndla.common.model.EmbedType.{Brightcove, ContentLink, IframeContent, Image}
import no.ndla.search.model.domain.EmbedValues
import no.ndla.testbase.UnitTestSuiteBase

class SearchConverterTest extends UnitTestSuiteBase {

  test("That extracting imageids and videoids works") {
    {
      val imageId = "123"
      val html    =
        s"""<section><h1>Hello my dear friends</h1><ndlaembed data-resource="image" data-resource_id="$imageId"></ndlaembed>"""

      val expected = List(EmbedValues(id = List(imageId), resource = Some(Image), language = "nb"))

      SearchConverter.getEmbedValues(html, "nb") should be(expected)
    }
    {
      val videoId = "5796284585001"
      val html    =
        s"""<section><h1>Hello my dear friends</h1><ndlaembed data-account="4806596774001" data-caption="Kildebruk" data-player="BkLm8fT" data-resource="brightcove" data-videoid="$videoId"></ndlaembed>"""

      val expected = List(EmbedValues(id = List(videoId), resource = Some(Brightcove), language = "nb"))
      SearchConverter.getEmbedValues(html, "nb") should be(expected)
    }
  }

  test("That extracting videoids from html strips timestamps") {
    val videoId        = "2398472394"
    val videoIdAndData = s"$videoId&amp;t="
    val html           =
      s"""<section><h1>Hello my dear friends</h1><ndlaembed data-resource="brightcove" data-videoid="$videoIdAndData"></ndlaembed>"""

    val expected = List(EmbedValues(id = List(videoId), resource = Some(Brightcove), language = "nb"))

    SearchConverter.getEmbedValues(html, "nb") should be(expected)
  }

  test("That extracting ids from urls works") {
    {
      val videoId        = "1234"
      val videoIdAndData = s"https://ndla2.filmiundervisning.no/film/$videoId"
      val html           =
        s"""<section><h1>Hello my dear friends</h1><ndlaembed data-resource="iframe" data-url="$videoIdAndData"></ndlaembed>"""

      val expected =
        List(EmbedValues(id = List(videoIdAndData, videoId), resource = Some(IframeContent), language = "nb"))
      SearchConverter.getEmbedValues(html, "nb") should be(expected)
    }
    {
      val videoId  = "MSUI20000011"
      val videoUrl = s"https://static.nrk.no/ludo/latest/video-embed.html#id=$videoId"
      val html     =
        s"""<section><h1>Hello my dear friends</h1><ndlaembed data-resource="iframe" data-url="$videoUrl" data-type="iframe"></ndlaembed>"""

      val expected = List(EmbedValues(id = List(videoUrl, videoId), resource = Some(IframeContent), language = "nb"))
      SearchConverter.getEmbedValues(html, "nb") should be(expected)
    }
  }

  test("That content-link ids are indexed with content type, defaulting to article") {
    def idsFor(attributes: String): List[EmbedValues] = SearchConverter.getEmbedValues(
      s"""<section><ndlaembed data-resource="content-link" data-content-id="3"$attributes>Link</ndlaembed></section>""",
      "nb",
    )
    def expected(typedId: String) =
      List(EmbedValues(id = List("3", typedId), resource = Some(ContentLink), language = "nb"))

    idsFor(""" data-content-type="article"""") should be(expected("article:3"))
    idsFor(""" data-content-type="learningpath"""") should be(expected("learningpath:3"))
    idsFor("") should be(expected("article:3"))
  }

}
