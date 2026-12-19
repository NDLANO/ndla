/*
 * Part of NDLA draft-api
 * Copyright (C) 2017 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.draftapi.model.domain

import no.ndla.common.model.NDLADate
import no.ndla.common.model.domain.Responsible
import no.ndla.common.model.domain.draft.Draft
import no.ndla.database.{ColumnDecoder, NdlaSQLSyntaxSupport, Row}
import no.ndla.draftapi.Props
import scalikejdbc.*

import scala.util.Try

class DBDraft(using props: Props) extends NdlaSQLSyntaxSupport[Draft] {
  override def tableName                  = "articledata"
  override def schemaName: Option[String] = Some(props.MetaSchema)

  def fromResultSet(dr: SyntaxProvider[Draft])(row: Row): Try[Draft] = fromResultSet(dr.resultName)(row)

  def fromResultSet(dr: ResultName[Draft])(row: Row): Try[Draft] = for {
    meta                 <- row.required[Draft](dr.c("document"))(using ColumnDecoder.json)
    slug                 <- row.optional[String](dr.c("slug"))
    externalIds          <- row.optional[List[Option[String]]](dr.c("external_id"))
    responsibleId        <- row.optional[String](dr.c("responsible"))
    responsibleUpdatedAt <- row.optional[NDLADate](dr.c("responsible_updated_at"))
    id                   <- row.required[Long](dr.c("article_id"))
    revision             <- row.required[Int](dr.c("revision"))
  } yield meta.copy(
    id = Some(id),
    revision = Some(revision),
    externalIds = externalIds.map(_.flatten).filter(_.nonEmpty),
    slug = slug,
    responsible = responsibleId.zip(responsibleUpdatedAt).map(Responsible.apply),
  )
}
