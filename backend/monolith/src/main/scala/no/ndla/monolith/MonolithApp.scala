/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith

import scala.util.Properties.propOrNone
import scala.util.{Failure, Success, Try}

/** The applications the monolith can run, with the port each listens on unless `<SCOPE>APPLICATION_PORT` says
  * otherwise. The ports are the ones the local docker-compose setup publishes.
  */
enum MonolithApp(val name: String, val defaultPort: Int, val hasDatabase: Boolean) {
  case ArticleApi      extends MonolithApp("article-api", 30002, true)
  case AudioApi        extends MonolithApp("audio-api", 30014, true)
  case ConceptApi      extends MonolithApp("concept-api", 30018, true)
  case DraftApi        extends MonolithApp("draft-api", 30022, true)
  case FrontpageApi    extends MonolithApp("frontpage-api", 30025, true)
  case ImageApi        extends MonolithApp("image-api", 30001, true)
  case LearningpathApi extends MonolithApp("learningpath-api", 30008, true)
  case MyndlaApi       extends MonolithApp("myndla-api", 30026, true)
  case OembedProxy     extends MonolithApp("oembed-proxy", 30009, false)
  case SearchApi       extends MonolithApp("search-api", 30021, false)
  case TaxonomyApi     extends MonolithApp("taxonomy-api", 5000, false)

  /** The prefix of the properties scoped to this application, see [[no.ndla.common.configuration.BaseProps.propScope]].
    */
  def scope: String = s"${name.toUpperCase.nn.replace('-', '_')}__"

  /** The property other applications read this application's host from, e.g. `ARTICLE_API_HOST`. */
  def hostKey: String = s"${name.toUpperCase.nn.replace('-', '_')}_HOST"

  def port: Int = propOrNone(s"${scope}APPLICATION_PORT").flatMap(_.toIntOption).getOrElse(defaultPort)
}

object MonolithApp {
  val AppsKey = "MONOLITH_APPS"

  /** The applications listed in `MONOLITH_APPS` (comma separated), or all of them. */
  def enabled: Try[Set[MonolithApp]] =
    propOrNone(AppsKey).map(_.split(',').toList.map(_.trim.nn).filter(_.nonEmpty)) match {
      case None | Some(Nil) => Success(values.toSet)
      case Some(names)      =>
        val unknown = names.filterNot(name => values.exists(_.name == name))
        if (unknown.isEmpty) Success(values.filter(app => names.contains(app.name)).toSet)
        else Failure(
          IllegalArgumentException(
            s"Unknown applications in $AppsKey: ${unknown.mkString(", ")}. Known: ${values.map(_.name).mkString(", ")}"
          )
        )
    }
}
