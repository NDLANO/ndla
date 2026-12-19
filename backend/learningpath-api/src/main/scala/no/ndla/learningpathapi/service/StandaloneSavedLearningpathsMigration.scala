/*
 * Part of NDLA learningpath-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.learningpathapi.service

import com.typesafe.scalalogging.StrictLogging
import no.ndla.common.job.StandaloneJob
import no.ndla.common.model.api.FavoritedResourceDTO
import no.ndla.common.model.domain.ResourceType
import no.ndla.database.DBUtility
import no.ndla.learningpathapi.Props
import no.ndla.learningpathapi.repository.LearningPathRepository
import no.ndla.network.clients.MyNDLAApiClient

import scala.annotation.tailrec
import scala.util.{Failure, Success, Try}

/** Copies the learningpaths that users have favorited in MyNDLA (as resources in folders) over to the saved
  * learningpaths of learningpath-api. Favorites that point to missing or deleted learningpaths are skipped, and the
  * favorites in MyNDLA are left untouched. Safe to run more than once, since already saved learningpaths are ignored.
  */
class StandaloneSavedLearningpathsMigration(using
    props: Props,
    myndlaApiClient: MyNDLAApiClient,
    learningPathRepository: LearningPathRepository,
    dbUtility: DBUtility,
) extends StandaloneJob,
      StrictLogging {
  private val PageSize = 500

  override val name: String = "migrate-favorited-learningpaths"

  override def execute(): Try[Unit] = migratePage(page = 1, Counts.empty).map { counts =>
    logger.info(
      s"Migrated favorited learningpaths: ${counts.saved} saved, ${counts.alreadySaved} already saved or missing, ${counts.invalid} invalid"
    )
  }

  private case class Counts(saved: Int, alreadySaved: Int, invalid: Int) {
    def +(other: Counts): Counts =
      Counts(saved + other.saved, alreadySaved + other.alreadySaved, invalid + other.invalid)
  }
  private object Counts {
    val empty: Counts = Counts(0, 0, 0)
  }

  @tailrec
  private def migratePage(page: Int, counts: Counts): Try[Counts] =
    myndlaApiClient.getFavoritedResources(ResourceType.Learningpath, page, PageSize) match {
      case Failure(ex)                             => Failure(ex)
      case Success(favorites) if favorites.isEmpty => Success(counts)
      case Success(favorites)                      =>
        logger.info(s"Migrating page $page with ${favorites.size} favorited learningpaths")
        migrateFavorites(favorites) match {
          case Failure(ex)                                      => Failure(ex)
          case Success(pageCounts) if favorites.size < PageSize => Success(counts + pageCounts)
          case Success(pageCounts)                              => migratePage(page + 1, counts + pageCounts)
        }
    }

  private def migrateFavorites(favorites: List[FavoritedResourceDTO]): Try[Counts] = dbUtility.rollbackOnFailure {
    implicit session =>
      favorites.foldLeft[Try[Counts]](Success(Counts.empty)) { (acc, favorite) =>
        acc.flatMap { counts =>
          favorite.resourceId.toLongOption match {
            case None =>
              logger.warn(s"Skipping favorite with invalid learningpath id '${favorite.resourceId}'")
              Success(counts + Counts(0, 0, 1))
            case Some(id) => learningPathRepository
                .saveExistingLearningPath(id, favorite.feideId, favorite.favoritedDate)
                .map(created =>
                  counts + (
                    if (created) Counts(1, 0, 0)
                    else Counts(0, 1, 0)
                  )
                )
          }
        }
      }
  }
}
