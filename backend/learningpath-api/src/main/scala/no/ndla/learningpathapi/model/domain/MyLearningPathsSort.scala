/*
 * Part of NDLA learningpath-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.learningpathapi.model.domain

import enumeratum.*
import sttp.tapir.Codec.PlainCodec
import sttp.tapir.Schema
import sttp.tapir.codec.enumeratum.*

sealed abstract class MyLearningPathsSort(override val entryName: String) extends EnumEntry

object MyLearningPathsSort extends Enum[MyLearningPathsSort] with CirceEnum[MyLearningPathsSort] {
  case object ByCreatedDesc extends MyLearningPathsSort("-created")
  case object ByCreatedAsc  extends MyLearningPathsSort("created")
  case object ByTitleAsc    extends MyLearningPathsSort("title")
  case object ByTitleDesc   extends MyLearningPathsSort("-title")

  val values: IndexedSeq[MyLearningPathsSort] = findValues

  val all: Seq[String] = values.map(_.entryName)

  implicit val schema: Schema[MyLearningPathsSort]    = schemaForEnumEntry[MyLearningPathsSort]
  implicit val codec: PlainCodec[MyLearningPathsSort] = plainCodecEnumEntry[MyLearningPathsSort]
}
