/*
 * Part of NDLA common
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.common.model.api

import io.circe.generic.semiauto.{deriveDecoder, deriveEncoder}
import io.circe.{Decoder, Encoder}
import no.ndla.common.model.NDLADate
import sttp.tapir.Schema.annotations.description

@description("A resource a user has favorited in MyNDLA")
case class FavoritedResourceDTO(
    @description("Feide id of the user that favorited the resource")
    feideId: String,
    @description("Id of the resource, as used by the api that owns the resource type")
    resourceId: String,
    @description("When the user first favorited the resource")
    favoritedDate: NDLADate,
)

object FavoritedResourceDTO {
  implicit val encoder: Encoder[FavoritedResourceDTO] = deriveEncoder
  implicit val decoder: Decoder[FavoritedResourceDTO] = deriveDecoder
}
