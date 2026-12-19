/*
 * Part of NDLA learningpath-api
 * Copyright (C) 2016 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.learningpathapi.service

import no.ndla.common.model.api.learningpath.{
  LearningPathV2DTO,
  LearningStepV2DTO,
  LearningPathTagsDTO,
  MyLearningPathsResultDTO,
}
import cats.implicits.*
import no.ndla.common.errors.{AccessDeniedException, NotFoundException, ValidationException}
import no.ndla.common.model.api as commonApi
import no.ndla.common.model.domain.learningpath
import no.ndla.common.model.domain.learningpath.{LearningPath, LearningPathStatus, StepStatus}
import no.ndla.learningpathapi.model.api.*
import no.ndla.learningpathapi.model.domain.*
import no.ndla.learningpathapi.model.domain.UserInfo.*
import no.ndla.learningpathapi.repository.LearningPathRepository
import no.ndla.network.model.{CombinedUser, CombinedUserRequired, CombinedUserWithMyNDLAUser, FeideUserWrapper}
import no.ndla.network.tapir.Cachable

import scala.math.max
import scala.util.{Failure, Success, Try}

class ReadService(using learningPathRepository: LearningPathRepository, converterService: ConverterService) {
  def tags: Try[List[LearningPathTagsDTO]] = {
    learningPathRepository.allPublishedTags.map(_.map(tags => LearningPathTagsDTO(tags.tags, tags.language)))
  }

  def contributors: Try[List[commonApi.AuthorDTO]] = {
    learningPathRepository
      .allPublishedContributors
      .map(_.map(author => commonApi.AuthorDTO(author.`type`, author.name)))
  }

  def withOwnerV2(
      user: CombinedUserRequired,
      language: String,
      fallback: Boolean,
      sort: MyLearningPathsSort,
      pageSize: Int,
      page: Int,
  ): Try[MyLearningPathsResultDTO] = {
    for {
      totalCount    <- learningPathRepository.countWithOwner(user.id)
      learningpaths <- learningPathRepository.withOwner(user.id, language, sort, pageSize, page)
      results        =
        learningpaths.flatMap(value => converterService.asApiLearningpathV2(value, language, fallback, user).toOption)
    } yield MyLearningPathsResultDTO(totalCount = totalCount, page = page, pageSize = pageSize, results = results)
  }

  def savedLearningPaths(
      user: FeideUserWrapper,
      language: String,
      fallback: Boolean,
      page: Int,
      pageSize: Int,
  ): Try[SavedLearningPathsResultDTO] = {
    val feideId  = user.user.feideId
    val combined = CombinedUserWithMyNDLAUser(None, user)
    for {
      total <- learningPathRepository.countSavedByUser(feideId)
      paths <- learningPathRepository.getSavedByUser(feideId, pageSize, page)
      dtos   = paths.flatMap(converterService.asApiLearningpathV2(_, language, fallback, combined).toOption)
    } yield SavedLearningPathsResultDTO(total, page, pageSize, dtos)
  }

  def savedIds(learningPathIds: Seq[Long], user: FeideUserWrapper): Try[SavedLearningPathIdsDTO] =
    learningPathRepository
      .savedLearningPathIds(learningPathIds, user.user.feideId)
      .map(saved => SavedLearningPathIdsDTO(learningPathIds.filter(saved.contains).distinct))

  def withIdV2List(
      ids: Seq[Long],
      language: String,
      fallback: Boolean,
      page: Int,
      pageSize: Int,
      userInfo: CombinedUser,
  ): Try[Cachable[List[LearningPathV2DTO]]] = {
    if (ids.isEmpty) Failure(ValidationException("ids", "Query parameter 'ids' is missing"))
    else {
      val offset = (page - 1) * pageSize
      learningPathRepository
        .pageWithIds(ids, pageSize, offset)
        .flatMap { found =>
          val learningpaths = found
            .map(_.isOwnerOrPublic(userInfo))
            .collect { case Success(lp) =>
              lp
            }
          val canBeCached = !learningpaths.exists(_.isPathUserSpecific(userInfo))
          learningpaths
            .map(lp => converterService.asApiLearningpathV2(lp, language, fallback, userInfo))
            .sequence
            .map(Cachable(_, canBeCached))
        }
    }
  }

  def withIdV2(
      learningPathId: Long,
      language: String,
      fallback: Boolean,
      user: CombinedUser,
  ): Try[Cachable[LearningPathV2DTO]] = {
    withIdAndAccessGranted(learningPathId, user).flatMap(lp =>
      converterService.asApiLearningpathV2(lp, language, fallback, user).map(Cachable(_, !lp.isPathUserSpecific(user)))
    )
  }

  def statusFor(learningPathId: Long, user: CombinedUser): Try[Cachable[LearningPathStatusDTO]] = {
    withIdAndAccessGranted(learningPathId, user).map(lp => Cachable(LearningPathStatusDTO(lp.status), !lp.isPrivate))
  }

  def learningStepStatusForV2(
      learningPathId: Long,
      learningStepId: Long,
      language: String,
      fallback: Boolean,
      user: CombinedUser,
  ): Try[Cachable[LearningStepStatusDTO]] = {
    learningstepV2For(learningPathId, learningStepId, language, fallback, user).map(
      _.map(ls => LearningStepStatusDTO(ls.status))
    )
  }

  def learningstepsForWithStatusV2(
      learningPathId: Long,
      status: StepStatus,
      language: String,
      fallback: Boolean,
      user: CombinedUser,
  ): Try[Cachable[LearningStepContainerSummaryDTO]] = {
    withIdAndAccessGranted(learningPathId, user) match {
      case Success(lp) =>
        converterService.asLearningStepContainerSummary(status, lp, language, fallback).map(Cachable(_, !lp.isPrivate))
      case Failure(ex) => Failure(ex)
    }
  }

  def learningstepV2For(
      learningPathId: Long,
      learningStepId: Long,
      language: String,
      fallback: Boolean,
      user: CombinedUser,
  ): Try[Cachable[LearningStepV2DTO]] = {
    withIdAndAccessGranted(learningPathId, user) match {
      case Success(lp) => learningPathRepository
          .learningStepWithId(learningPathId, learningStepId)
          .flatMap {
            case Some(ls) => converterService
                .asApiLearningStepV2(ls, lp, language, fallback, user)
                .map(Cachable(_, !(lp.isPrivate || ls.isStepUserSpecific(user))))
            case None => Failure(
                NotFoundException(
                  s"Learningstep with id $learningStepId for learningpath with id $learningPathId not found"
                )
              )
          }
      case Failure(ex) => Failure(ex)
    }
  }

  def withIdAndAccessGranted(learningPathId: Long, user: CombinedUser): Try[LearningPath] = {
    learningPathRepository
      .withId(learningPathId)
      .flatMap {
        case Some(learningPath) => learningPath.isOwnerOrPublic(user)
        case None               => Failure(NotFoundException(s"Could not find learningPath with id $learningPathId"))
      }
  }

  def getLearningPathDomainDump(
      pageNo: Int,
      pageSize: Int,
      onlyIncludePublished: Boolean,
  ): Try[LearningPathDomainDumpDTO] = {
    val (safePageNo, safePageSize) = (max(pageNo, 1), max(pageSize, 0))

    val resultFunc =
      if (onlyIncludePublished) learningPathRepository.getPublishedLearningPathByPage
      else learningPathRepository.getAllLearningPathsByPage

    val totalCount =
      if (onlyIncludePublished) learningPathRepository.publishedLearningPathCount
      else learningPathRepository.learningPathCount

    for {
      count   <- totalCount
      results <- resultFunc(safePageSize, (safePageNo - 1) * safePageSize)
    } yield LearningPathDomainDumpDTO(count, safePageNo, safePageSize, results)
  }

  def externalLinkSamples(user: CombinedUser): Try[List[LearningPathV2DTO]] = {
    if (user.isAdmin) {
      learningPathRepository
        .getExternalLinkStepSamples()
        .map(_.flatMap(lp => converterService.asApiLearningpathV2(lp, "all", fallback = true, user).toOption))
    } else {
      Failure(AccessDeniedException("You do not have access to this resource."))
    }
  }

  def learningPathWithStatus(status: LearningPathStatus, user: CombinedUser): Try[List[LearningPathV2DTO]] = {
    if (user.isAdmin) {
      learningPathRepository
        .learningPathsWithStatus(status)
        .map(_.flatMap(lp => converterService.asApiLearningpathV2(lp, "all", fallback = true, user).toOption))
    } else {
      Failure(AccessDeniedException("You do not have access to this resource."))
    }
  }
}
