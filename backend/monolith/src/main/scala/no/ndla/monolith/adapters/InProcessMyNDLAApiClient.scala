/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith.adapters

import no.ndla.common.configuration.BaseProps
import no.ndla.common.model.api.{MyNDLABundleDTO, SingleResourceStatsDTO}
import no.ndla.common.model.domain.ResourceType
import no.ndla.myndlaapi.ComponentRegistry
import no.ndla.network.clients.MyNDLAApiClient
import no.ndla.network.model.*
import sttp.model.Method

import scala.util.{Failure, Success, Try}

/** [[MyNDLAApiClient]] that calls myndla-api in this JVM. */
class InProcessMyNDLAApiClient(myndla: => ComponentRegistry)(using props: BaseProps) extends MyNDLAApiClient {
  private lazy val target = InProcessTarget(props.MyNDLAApiHost, myndla.errorHandling, myndla.errorHelpers)

  override def getStatsFor(id: String, resourceTypes: List[ResourceType]): Try[List[SingleResourceStatsDTO]] = {
    val types = resourceTypes.map(_.toString)
    target.callTry(Method.GET, s"/myndla-api/v1/stats/favorites/${types.mkString(",")}/$id") {
      myndla.folderReadService.getFavouriteStatsForResource(List(id), types)
    }
  }

  override def getMyNDLABundle: Try[MyNDLABundleDTO] = target
    .callTry(Method.GET, "/myndla-api/v1/stats/favorites")(myndla.folderReadService.getAllTheFavorites)
    .map(favorites => MyNDLABundleDTO(favorites))

  override def getFeideUserWrapperFromIdToken(idToken: FeideIdToken): Either[AuthException, FeideUserWrapper] =
    target.callTry(Method.POST, "/intern/get-user")(myndla.userService.getFeideUserWrapperFromIdToken(idToken)) match {
      case Success(Some(userWrapper)) => Right(userWrapper)
      case Success(None)              => Left(MissingFeideUserException())
      case Failure(ex)                => Left(GetFeideUserWrapperException(ex))
    }
}
