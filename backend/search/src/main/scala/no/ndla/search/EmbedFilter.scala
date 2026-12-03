/*
 * Part of NDLA search
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.search

import no.ndla.language.Language
import no.ndla.search.model.domain.EmbedValues

/** The embed id/resource filter used in a search. Used to find which of the requested embed ids a document contains,
  * using the same rules as the nested `embedResourcesAndIds` query.
  */
case class EmbedFilter(ids: List[String], resources: List[String], language: String, fallback: Boolean) {
  private val idSet = ids.toSet

  private def matches(embed: EmbedValues): Boolean = {
    val resourceMatches = resources.isEmpty || embed.resource.exists(r => resources.contains(r.entryName))
    val languageMatches = language == Language.AllLanguages || fallback || embed.language == language
    resourceMatches && languageMatches
  }

  def matchingIds(embeds: List[EmbedValues]): List[String] = embeds
    .filter(matches)
    .flatMap(_.id)
    .filter(idSet.contains)
    .distinct
}

object EmbedFilter {

  /** Returns a filter only if ids are requested, since matching ids are only meaningful then. */
  def fromSettings(
      ids: List[String],
      resources: List[String],
      language: String,
      fallback: Boolean,
  ): Option[EmbedFilter] = Option.when(ids.nonEmpty)(EmbedFilter(ids, resources, language, fallback))
}
