/*
 * Part of NDLA image-api
 * Copyright (C) 2017 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.imageapi.model.api

import io.circe.generic.semiauto.{deriveDecoder, deriveEncoder}
import io.circe.{Decoder, Encoder}
import no.ndla.common.model.api.{CopyrightDTO, UpdateOrDelete}
import no.ndla.common.model.domain.AiGenerated
import no.ndla.imageapi.model.domain.ModelReleasedStatus
import sttp.tapir.Schema.annotations.description

@description("Meta information for the image")
case class UpdateImageMetaInformationDTO(
    @description("ISO 639-1 code that represents the language")
    language: String,
    @description("Title for the image")
    title: Option[String],
    @description("Alternative text for the image")
    alttext: UpdateOrDelete[String],
    @description("Describes the copyright information for the image")
    copyright: Option[CopyrightDTO],
    @description("Searchable tags for the image")
    tags: Option[Seq[String]],
    @description("Caption for the image")
    caption: Option[String],
    @description("Describes if the model has released use of the image")
    modelReleased: Option[ModelReleasedStatus],
    @description("Whether the image is inactive")
    inactive: Option[Boolean],
    @description("Describes whether the image is AI generated")
    aiGenerated: Option[AiGenerated],
    @description(
      "The existing original files to keep, with their notes. Files left out are deleted. Leave out to keep all"
    )
    originalFiles: Option[Seq[UpdateOriginalImageFileDTO]],
    @description("Notes for the uploaded `originalFiles` file parts, in the same order. Leave out if no notes")
    newOriginalFiles: Option[Seq[NewOriginalImageFileDTO]],
)

object UpdateImageMetaInformationDTO {
  implicit val encoder: Encoder[UpdateImageMetaInformationDTO] =
    UpdateOrDelete.filterMarkers(deriveEncoder[UpdateImageMetaInformationDTO])
  implicit val decoder: Decoder[UpdateImageMetaInformationDTO] = deriveDecoder
}
