/*
 * Part of NDLA myndla-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.myndlaapi.model.domain

import io.circe.generic.semiauto.{deriveDecoder, deriveEncoder}
import io.circe.{Decoder, Encoder}
import no.ndla.common.model.NDLADate
import no.ndla.common.model.domain.{Description, Title}
import no.ndla.language.Language.getSupportedLanguages
import no.ndla.database.{ColumnDecoder, NdlaSQLSyntaxSupport, Row}
import no.ndla.myndlaapi.Props
import scalikejdbc.*

import java.util.UUID
import scala.util.Try

case class Quiz(
    id: UUID,
    ownerId: String,
    revision: Option[Int],
    title: Seq[Title],
    description: Seq[Description],
    questions: Seq[Question],
    status: QuizStatus,
    created: NDLADate,
    updated: NDLADate,
    updatedBy: String,
    published: Option[NDLADate],
    displaySettings: DisplaySettings,
    completedCount: Option[Long],
) {
  def isOwner(ownerId: String): Boolean = this.ownerId == ownerId
  def isPublic: Boolean                 = this.status == QuizStatus.PUBLIC
  def isPrivate: Boolean                = this.status == QuizStatus.PRIVATE
  def supportedLanguages: Seq[String]   = getSupportedLanguages(title, description)
}

object Quiz {
  implicit val encoder: Encoder[Quiz] = deriveEncoder
  implicit val decoder: Decoder[Quiz] = deriveDecoder
}

class DBQuiz(using props: Props) extends NdlaSQLSyntaxSupport[Quiz] {
  override def tableName: String          = "quizzes"
  override def schemaName: Option[String] = Some(props.MetaSchema)

  def fromResultSet(qz: SyntaxProvider[Quiz])(row: Row): Try[Quiz] = {
    val column = (s: String) => qz.resultName.c(s)
    for {
      document       <- row.required[Quiz](column("document"))(using ColumnDecoder.json)
      id             <- row.required[UUID](column("id"))
      ownerId        <- row.required[String](column("owner_id"))
      revision       <- row.required[Int](column("revision"))
      completedCount <- row.required[Long](column("completed_count"))
    } yield document.copy(id = id, ownerId = ownerId, revision = Some(revision), completedCount = Some(completedCount))
  }
}
