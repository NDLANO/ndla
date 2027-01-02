/*
 * Part of NDLA search-api
 * Copyright (C) 2018 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.searchapi.integration

import no.ndla.common.model.domain.article.Article
import no.ndla.network.NdlaClient
import no.ndla.searchapi.Props

trait ArticleApiClient extends SearchApiClient[Article] {
  override val name = "articles"
}

class HttpArticleApiClient(val baseUrl: String)(using ndlaClient: NdlaClient, props: Props)
    extends ArticleApiClient,
      HttpSearchApiClient[Article] {
  override def dumpDomainPath: String = "intern/dump/article"
}
