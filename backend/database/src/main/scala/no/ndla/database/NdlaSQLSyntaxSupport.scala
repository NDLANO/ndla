/*
 * Part of NDLA database
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.database

import scalikejdbc.SQLSyntaxSupport

/** A [[SQLSyntaxSupport]] that loads column metadata through the application's own connection pool (registered by
  * [[DataSource.connectToDatabase]]) rather than the default one, which applications sharing a JVM can't share.
  */
trait NdlaSQLSyntaxSupport[A](using props: DatabaseProps) extends SQLSyntaxSupport[A] {
  override def connectionPoolName: Any = props.ApplicationName
}
