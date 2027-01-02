/*
 * Part of NDLA search-api
 * Copyright (C) 2017 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.searchapi.integration

import no.ndla.common.model.domain.draft.Draft
import no.ndla.network.NdlaClient
import no.ndla.searchapi.Props

trait DraftApiClient extends SearchApiClient[Draft] {
  override val name = "drafts"
}

class HttpDraftApiClient(val baseUrl: String)(using ndlaClient: NdlaClient, props: Props)
    extends DraftApiClient,
      HttpSearchApiClient[Draft] {
  override def dumpDomainPath: String = "intern/dump/article"
}
