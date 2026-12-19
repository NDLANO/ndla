/*
 * Part of NDLA search-api
 * Copyright (C) 2024 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.searchapi.integration

import no.ndla.common.model.domain.concept.Concept
import no.ndla.network.NdlaClient
import no.ndla.searchapi.Props

trait DraftConceptApiClient extends SearchApiClient[Concept] {
  override val name = "concepts"
}

class HttpDraftConceptApiClient(val baseUrl: String)(using ndlaClient: NdlaClient, props: Props)
    extends DraftConceptApiClient,
      HttpSearchApiClient[Concept] {
  override def dumpDomainPath: String = "intern/dump/draft-concept"
}
