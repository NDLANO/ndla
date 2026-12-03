/*
 * Part of NDLA common
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.common.model.domain

import enumeratum.*
import sttp.tapir.Codec.PlainCodec
import sttp.tapir.Schema
import sttp.tapir.codec.enumeratum.*

sealed abstract class PageTemplate(override val entryName: String) extends EnumEntry

object PageTemplate extends Enum[PageTemplate] with CirceEnum[PageTemplate] {
  case object Landing extends PageTemplate("landing")
  case object Article extends PageTemplate("article")

  val values: IndexedSeq[PageTemplate] = findValues

  def all: Seq[String] = PageTemplate.values.map(_.entryName)

  implicit def schema: Schema[PageTemplate]    = schemaForEnumEntry[PageTemplate]
  implicit def codec: PlainCodec[PageTemplate] = plainCodecEnumEntry[PageTemplate]
}
