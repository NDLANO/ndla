/*
 * Part of NDLA learningpath-api
 * Copyright (C) 2016 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.learningpathapi.controller

import no.ndla.common.model.api.learningpath.{LearningPathV2DTO, LearningStepV2DTO, MyLearningPathsResultDTO}
import cats.implicits.catsSyntaxEitherId
import no.ndla.common.model.api.CommaSeparatedList.*
import no.ndla.common.model.api.{AuthorDTO, LanguageCode, LicenseDTO}
import no.ndla.common.model.domain.learningpath
import no.ndla.common.model.domain.learningpath.{LearningPathStatus, StepStatus, VerificationStatus}
import no.ndla.language.Language
import no.ndla.language.Language.AllLanguages
import no.ndla.learningpathapi.Props
import no.ndla.learningpathapi.model.api.*
import no.ndla.learningpathapi.model.domain.*
import no.ndla.learningpathapi.service.search.{SearchConverterServiceComponent, SearchService}
import no.ndla.learningpathapi.service.{ConverterService, ReadService, UpdateService}
import no.ndla.mapping
import no.ndla.mapping.LicenseDefinition
import no.ndla.network.tapir.NoNullJsonPrinter.jsonBody
import no.ndla.network.tapir.TapirUtil.errorOutputsFor
import no.ndla.network.tapir.auth.{CombinedAuth, FeideAuth}
import no.ndla.network.tapir.{DynamicHeaders, ErrorHandling, ErrorHelpers, TapirController}
import sttp.model.StatusCode
import sttp.tapir.*
import sttp.tapir.generic.auto.*
import sttp.tapir.server.ServerEndpoint

import scala.util.{Failure, Success, Try}

class LearningpathControllerV2(using
    readService: ReadService,
    updateService: UpdateService,
    searchService: SearchService,
    converterService: ConverterService,
    searchConverterServiceComponent: SearchConverterServiceComponent,
    props: Props,
    errorHandling: ErrorHandling,
    errorHelpers: ErrorHelpers,
    combinedAuth: CombinedAuth,
    feideAuth: FeideAuth,
) extends TapirController {
  import errorHelpers.*
  import errorHandling.*

  override val serviceName: String         = "learningpaths"
  override val prefix: EndpointInput[Unit] = "learningpath-api" / "v2" / serviceName

  private val pathArticleId = path[Long]("article_id").description("Id of the article to search with")
  private val queryParam    =
    query[Option[String]]("query").description("Return only Learningpaths with content matching the specified query.")
  private val language = query[LanguageCode]("language")
    .description("The ISO 639-1 language code describing language.")
    .default(LanguageCode(Language.AllLanguages))
  private val pathLanguage = path[LanguageCode].description("The ISO 639-1 language describing language.")
  private val sort         = query[Option[String]]("sort").description(s"""The sorting used on results.
             The following are supported: ${Sort.all.mkString(", ")}.
             Default is by -relevance (desc) when query is set, and title (asc) when query is empty.""".stripMargin)
  private val pageNo   = query[Option[Int]]("page").description("The page number of the search hits to display.")
  private val pageSize =
    query[Option[Int]]("page-size").description("The number of search hits to display for each page.")
  private val pathLearningpathId = path[Long]("learningpath_id").description("Id of the learningpath.")
  private val pathLearningstepId = path[Long]("learningstep_id").description("Id of the learningstep.")
  private val tag                =
    query[Option[String]]("tag").description("Return only Learningpaths that are tagged with this exact tag.")
  private val learningpathIds = listQuery[Long]("ids").description(
    "Return only Learningpaths that have one of the provided ids. To provide multiple ids, separate by comma (,)."
  )
  private val licenseFilter = query[Option[String]]("filter").description(
    "Query for filtering licenses. Only licenses containing filter-string are returned."
  )
  private val fallback = query[Boolean]("fallback")
    .description("Fallback to existing language if language is specified.")
    .default(false)
  private val createResourceIfMissing = query[Boolean]("create-if-missing")
    .description("Create taxonomy resource if missing for learningPath")
    .default(false)
  private val learningPathStatus = path[LearningPathStatus]("STATUS").description("Status of LearningPaths")
  private val scrollId           = query[Option[String]]("search-context").description(
    s"""A unique string obtained from a search you want to keep scrolling in. To obtain one from a search, provide one of the following values: ${props.InitialScrollContextKeywords.mkString("[", ",", "]")}.
         |When scrolling, the parameters from the initial search is used, except in the case of '${this.language.name}' and '${this.fallback.name}'.
         |This value may change between scrolls. Always use the one in the latest scroll result (The context, if unused, dies after ${props.ElasticSearchScrollKeepAlive}).
         |If you are not paginating past ${props.ElasticSearchIndexMaxResultWindow} hits, you can ignore this and use '${this.pageNo.name}' and '${this.pageSize.name}' instead.
         |""".stripMargin
  )
  private val verificationStatus = query[Option[VerificationStatus]]("verificationStatus").description(
    "Return only learning paths that have this verification status."
  )
  private val ids = listQuery[Long]("ids").description(
    "Return only learningpaths that have one of the provided ids. To provide multiple ids, separate by comma (,)."
  )
  private val myPage = query[Int]("page")
    .description("The page number of the learningpaths to display.")
    .default(1)
    .validate(Validator.min(1))
  private val myPageSize = query[Int]("page-size")
    .description("The number of learningpaths to display for each page.")
    .default(10)
    .validate(Validator.min(0))
  private val mySort = query[MyLearningPathsSort]("sort")
    .description(
      s"The sorting used on results. The following are supported: ${MyLearningPathsSort.all.mkString(", ")}."
    )
    .default(MyLearningPathsSort.ByCreatedDesc)

  /** Does a scroll with [[SearchService]] If no scrollId is specified execute the function @orFunction in the second
    * parameter list.
    *
    * @param orFunction
    *   Function to execute if no scrollId in parameters (Usually searching)
    * @return
    *   A Try with scroll result, or the return of the orFunction (Usually a try with a search result).
    */
  private def scrollSearchOr(scrollId: Option[String], language: LanguageCode)(
      orFunction: => Try[(SearchResultV2DTO, DynamicHeaders)]
  ): Try[(SearchResultV2DTO, DynamicHeaders)] = scrollId match {
    case Some(scroll) if !props.InitialScrollContextKeywords.contains(scroll) =>
      searchService.scroll(scroll, language.code) match {
        case Success(scrollResult) =>
          val body    = searchConverterServiceComponent.asApiSearchResult(scrollResult)
          val headers = DynamicHeaders.fromMaybeValue("search-context", scrollResult.scrollId)
          Success((body, headers))
        case Failure(ex) => Failure(ex)
      }
    case _ => orFunction
  }

  private def search(
      query: Option[String],
      searchLanguage: String,
      tag: Option[String],
      idList: List[Long],
      sort: Option[Sort],
      pageSize: Option[Int],
      page: Option[Int],
      fallback: Boolean,
      verificationStatus: Option[VerificationStatus],
      shouldScroll: Boolean,
  ) = {
    val settings = query match {
      case Some(q) => SearchSettings(
          query = Some(q),
          withIdIn = idList,
          taggedWith = tag,
          withPaths = List.empty,
          language = Some(searchLanguage),
          sort = sort.getOrElse(Sort.ByRelevanceDesc),
          page = page,
          pageSize = pageSize,
          fallback = fallback,
          verificationStatus = verificationStatus,
          shouldScroll = shouldScroll,
          articleId = None,
          status = List(LearningPathStatus.PUBLISHED),
          grepCodes = List.empty,
        )
      case None => SearchSettings(
          query = None,
          withIdIn = idList,
          taggedWith = tag,
          withPaths = List.empty,
          language = Some(searchLanguage),
          sort = sort.getOrElse(Sort.ByTitleAsc),
          page = page,
          pageSize = pageSize,
          fallback = fallback,
          verificationStatus = verificationStatus,
          shouldScroll = shouldScroll,
          articleId = None,
          status = List(LearningPathStatus.PUBLISHED),
          grepCodes = List.empty,
        )
    }

    searchService.matchingQuery(settings) match {
      case Success(searchResult) =>
        val scrollHeader = DynamicHeaders.fromMaybeValue("search-context", searchResult.scrollId)
        val output       = searchConverterServiceComponent.asApiSearchResult(searchResult)
        Success((output, scrollHeader))
      case Failure(ex) => Failure(ex)
    }
  }

  override val endpoints: List[ServerEndpoint[Any, Eff]] = List(
    getLearningpaths,
    postSearch,
    getTags,
    getLicenses,
    getMyLearningpaths,
    getSavedLearningpaths,
    getSavedStatus,
    saveLearningpath,
    unsaveLearningpath,
    getContributors,
    getLearningPathExternalStepSamples,
    getLearningpathsByIds,
    getLearningpath,
    getLearningpathStatus,
    getLearningStepsInTrash,
    getLearningsteps,
    getLearningStep,
    fetchLearningPathContainingArticle,
    getLearningStepStatus,
    addLearningpath(),
    copyLearningpath,
    updateLearningPath(),
    addLearningStep(),
    updateLearningStep(),
    updatedLearningstepSeqNo,
    deleteLearningStepLanguage(),
    updateLearningStepStatus(),
    updateLearningPathStatus(),
    withStatus,
    deleteLearningPathLanguage(),
    deleteLearningpath(),
    deleteLearningStep(),
    updateLearningPathTaxonomy(),
  )

  private def getLearningpaths: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Find public learningpaths")
    .description("Show public learningpaths.")
    .in(queryParam)
    .in(tag)
    .in(learningpathIds)
    .in(language)
    .in(pageNo)
    .in(pageSize)
    .in(sort)
    .in(fallback)
    .in(scrollId)
    .in(verificationStatus)
    .out(jsonBody[SearchResultV2DTO])
    .out(EndpointOutput.derived[DynamicHeaders])
    .errorOut(errorOutputsFor(400))
    .serverLogicPure {
      case (query, tag, idList, language, pageNo, pageSize, sortStr, fallback, scrollId, verificationStatus) =>
        scrollSearchOr(scrollId, language) {
          val shouldScroll = scrollId.exists(props.InitialScrollContextKeywords.contains)
          search(
            query,
            language.code,
            tag,
            idList.values,
            Sort.valueOf(sortStr),
            pageSize,
            pageNo,
            fallback,
            verificationStatus,
            shouldScroll,
          )
        }.handleErrorsOrOk
    }

  private def postSearch: ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Find public learningpaths")
    .description("Show public learningpaths")
    .in("search")
    .in(jsonBody[SearchParamsDTO])
    .errorOut(errorOutputsFor(400))
    .out(jsonBody[SearchResultV2DTO])
    .out(EndpointOutput.derived[DynamicHeaders])
    .serverLogicPure { searchParams =>
      val language = searchParams.language.getOrElse(LanguageCode(AllLanguages))
      scrollSearchOr(searchParams.scrollId, language) {
        val shouldScroll = searchParams.scrollId.exists(props.InitialScrollContextKeywords.contains)
        search(
          query = searchParams.query,
          searchLanguage = language.code,
          tag = searchParams.tag,
          idList = searchParams.ids.getOrElse(List.empty),
          sort = searchParams.sort,
          pageSize = searchParams.pageSize,
          page = searchParams.page,
          fallback = searchParams.fallback.getOrElse(false),
          verificationStatus = searchParams.verificationStatus,
          shouldScroll = shouldScroll,
        )
      }.handleErrorsOrOk
    }

  private def getLearningpathsByIds: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch learningpaths that matches ids parameter.")
    .description("Returns learningpaths that matches ids parameter.")
    .in("ids")
    .in(ids)
    .in(fallback)
    .in(language)
    .in(pageSize)
    .in(pageNo)
    .errorOut(errorOutputsFor(400, 401, 403))
    .out(jsonBody[List[LearningPathV2DTO]])
    .out(EndpointOutput.derived[DynamicHeaders])
    .withOptionalMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (idList, fallback, language, pageSizeQ, pageNoQ) =>
        val pageSize = pageSizeQ.getOrElse(props.DefaultPageSize) match {
          case tooSmall if tooSmall < 1 => props.DefaultPageSize
          case x                        => x
        }
        val page = pageNoQ.getOrElse(1) match {
          case tooSmall if tooSmall < 1 => 1
          case x                        => x
        }
        readService
          .withIdV2List(idList.values, language.code, fallback, page, pageSize, user)
          .map(_.Ok())
          .handleErrorsOrOk
      }
    }

  private def getLearningpath: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch details about the specified learningpath")
    .description("Shows all information about the specified learningpath.")
    .in(pathLearningpathId)
    .in(language)
    .in(fallback)
    .out(jsonBody[LearningPathV2DTO])
    .out(EndpointOutput.derived[DynamicHeaders])
    .errorOut(errorOutputsFor(401, 403, 404))
    .withOptionalMyNDLAUserOrTokenUser
    .serverLogicPure { combinedUser =>
      { case (id, language, fallback) =>
        readService.withIdV2(id, language.code, fallback, combinedUser).map(_.Ok()).handleErrorsOrOk
      }
    }

  private def getLearningpathStatus: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Show status information for the learningpath")
    .description("Shows publishingstatus for the learningpath")
    .in(pathLearningpathId / "status")
    .out(jsonBody[LearningPathStatusDTO])
    .out(EndpointOutput.derived[DynamicHeaders])
    .errorOut(errorOutputsFor(401, 403, 404))
    .withOptionalMyNDLAUserOrTokenUser
    .serverLogicPure { maybeUser => id =>
      readService.statusFor(id, maybeUser).map(_.Ok()).handleErrorsOrOk
    }

  private def getLearningsteps: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch learningsteps for given learningpath")
    .description("Show all learningsteps for given learningpath id")
    .in(pathLearningpathId / "learningsteps")
    .in(fallback)
    .in(language)
    .out(jsonBody[LearningStepContainerSummaryDTO])
    .out(EndpointOutput.derived[DynamicHeaders])
    .errorOut(errorOutputsFor(401, 403, 404))
    .withOptionalMyNDLAUserOrTokenUser
    .serverLogicPure { maybeUser =>
      { case (id, fallback, language) =>
        readService
          .learningstepsForWithStatusV2(id, StepStatus.ACTIVE, language.code, fallback, maybeUser)
          .map(_.Ok())
          .handleErrorsOrOk
      }
    }

  private def getLearningStep: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch details about the specified learningstep")
    .description("Show the given learningstep for the given learningpath")
    .in(pathLearningpathId / "learningsteps" / pathLearningstepId)
    .in(language)
    .in(fallback)
    .out(jsonBody[LearningStepV2DTO])
    .out(EndpointOutput.derived[DynamicHeaders])
    .errorOut(errorOutputsFor(401, 403, 404))
    .withOptionalMyNDLAUserOrTokenUser
    .serverLogicPure { maybeUser =>
      { case (pathId, stepId, language, fallback) =>
        readService.learningstepV2For(pathId, stepId, language.code, fallback, maybeUser).map(_.Ok()).handleErrorsOrOk
      }
    }

  private def getLearningStepsInTrash: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch deleted learningsteps for given learningpath")
    .description("Show all learningsteps for the given learningpath that are marked as deleted")
    .in(pathLearningpathId / "learningsteps" / "trash")
    .in(language)
    .in(fallback)
    .out(jsonBody[LearningStepContainerSummaryDTO])
    .errorOut(errorOutputsFor(401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (id, language, fallback) =>
        readService
          .learningstepsForWithStatusV2(id, StepStatus.DELETED, language.code, fallback, user)
          .map(_.value)
          .handleErrorsOrOk
      }
    }

  private def getLearningStepStatus: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Show status information for learningstep")
    .description("Shows status for the learningstep")
    .in(pathLearningpathId / "learningsteps" / pathLearningstepId / "status")
    .in(fallback)
    .out(jsonBody[LearningStepStatusDTO])
    .out(EndpointOutput.derived[DynamicHeaders])
    .errorOut(errorOutputsFor(401, 403, 404))
    .withOptionalMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (pathId, stepId, fallback) =>
        readService
          .learningStepStatusForV2(pathId, stepId, props.DefaultLanguage, fallback, user)
          .map(_.Ok())
          .handleErrorsOrOk
      }
    }

  private def getMyLearningpaths: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch the learningpaths you have created")
    .description("Shows your learningpaths, paginated.")
    .in("mine")
    .in(mySort)
    .in(myPageSize)
    .in(myPage)
    .out(jsonBody[MyLearningPathsResultDTO])
    .errorOut(errorOutputsFor(400, 401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (sort, pageSize, page) =>
        readService.withOwnerV2(user, props.DefaultLanguage, true, sort, pageSize, page).handleErrorsOrOk
      }
    }

  private def getSavedLearningpaths: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch learningpaths the authenticated user has saved")
    .description("Shows the learningpaths the authenticated user has saved, most recently saved first.")
    .in("saved")
    .in(language)
    .in(fallback)
    .in(pageNo)
    .in(pageSize)
    .out(jsonBody[SavedLearningPathsResultDTO])
    .errorOut(errorOutputsFor(400, 401, 403))
    .withFeideUser
    .serverLogicPure { feide =>
      { case (lang, fallback, page, size) =>
        readService
          .savedLearningPaths(
            feide,
            lang.code,
            fallback,
            page.getOrElse(1).max(1),
            size.getOrElse(props.DefaultPageSize).max(1),
          )
          .handleErrorsOrOk
      }
    }

  private def getSavedStatus: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Check which of the given learningpaths are saved")
    .description("Returns the ids, out of the provided ones, that the authenticated user has saved.")
    .in("saved" / "status")
    .in(ids)
    .out(jsonBody[SavedLearningPathIdsDTO])
    .errorOut(errorOutputsFor(400, 401, 403))
    .withFeideUser
    .serverLogicPure { feide => idList =>
      readService.savedIds(idList.values, feide).handleErrorsOrOk
    }

  private def saveLearningpath: ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Save a learningpath")
    .description("Saves a MyNDLA learningpath to the authenticated user's saved learningpaths.")
    .in(pathLearningpathId / "save")
    .out(noContent)
    .errorOut(errorOutputsFor(400, 401, 403, 404))
    .withFeideUser
    .serverLogicPure { feide => pathId =>
      updateService.saveLearningPath(pathId, feide).handleErrorsOrOk
    }

  private def unsaveLearningpath: ServerEndpoint[Any, Eff] = endpoint
    .delete
    .summary("Remove a saved learningpath")
    .description("Removes a learningpath from the authenticated user's saved learningpaths.")
    .in(pathLearningpathId / "save")
    .out(noContent)
    .errorOut(errorOutputsFor(401, 403))
    .withFeideUser
    .serverLogicPure { feide => pathId =>
      updateService.unsaveLearningPath(pathId, feide).handleErrorsOrOk
    }

  def getLicenses: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Show all valid licenses")
    .description("Shows all valid licenses")
    .in("licenses")
    .in(licenseFilter)
    .out(jsonBody[Seq[LicenseDTO]])
    .errorOut(errorOutputsFor(401, 403, 404))
    .serverLogicPure { license =>
      val licenses: Seq[LicenseDefinition] = license match {
        case None         => mapping.License.getLicenses
        case Some(filter) => mapping.License.getLicenses.filter(_.license.toString.contains(filter))
      }
      licenses.map(x => LicenseDTO(x.license.toString, Option(x.description), x.url)).asRight
    }

  private def addLearningpath(): ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Store new learningpath")
    .description("Adds the given learningpath")
    .in(jsonBody[NewLearningPathV2DTO])
    .out(statusCode(StatusCode.Created).and(jsonBody[LearningPathV2DTO]))
    .out(EndpointOutput.derived[DynamicHeaders])
    .errorOut(errorOutputsFor(400, 401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user => newLearningPath =>
      updateService.addLearningPathV2(newLearningPath, user) match {
        case Failure(ex)           => returnLeftError(ex)
        case Success(learningPath) =>
          logger.info(s"CREATED LearningPath with ID =  ${learningPath.id}")
          val headers = DynamicHeaders.fromValue("Location", learningPath.metaUrl)
          (learningPath, headers).asRight
      }
    }

  private def copyLearningpath: ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Copy given learningpath and store it as a new learningpath")
    .description("Copies the given learningpath, with the option to override some fields")
    .in(pathLearningpathId / "copy")
    .in(jsonBody[NewCopyLearningPathV2DTO])
    .out(statusCode(StatusCode.Created).and(jsonBody[LearningPathV2DTO]))
    .out(EndpointOutput.derived[DynamicHeaders])
    .errorOut(errorOutputsFor(400, 401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (pathId, newLearningPath) =>
        updateService
          .newFromExistingV2(pathId, newLearningPath, user)
          .map(learningPath => {
            logger.info(s"COPIED LearningPath with ID =  ${learningPath.id}")
            val headers = DynamicHeaders.fromValue("Location", learningPath.metaUrl)
            (learningPath, headers)
          })
          .handleErrorsOrOk
      }
    }

  private def updateLearningPath(): ServerEndpoint[Any, Eff] = endpoint
    .patch
    .summary("Update given learningpath")
    .description("Updates the given learningPath")
    .in(pathLearningpathId)
    .in(jsonBody[UpdatedLearningPathV2DTO])
    .out(jsonBody[LearningPathV2DTO])
    .errorOut(errorOutputsFor(400, 401, 403, 404, 409))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (pathId, newLearningPath) =>
        updateService.updateLearningPathV2(pathId, newLearningPath, user).handleErrorsOrOk
      }
    }

  private def addLearningStep(): ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Add new learningstep to learningpath")
    .description("Adds the given LearningStep")
    .in(pathLearningpathId / "learningsteps")
    .in(jsonBody[NewLearningStepV2DTO])
    .out(statusCode(StatusCode.Created).and(jsonBody[LearningStepV2DTO]))
    .out(EndpointOutput.derived[DynamicHeaders])
    .errorOut(errorOutputsFor(400, 401, 403, 404, 502))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (pathId, newLearningStep) =>
        updateService
          .addLearningStepV2(pathId, newLearningStep, user)
          .map { learningStep =>
            logger.info(s"CREATED LearningStep with ID =  ${learningStep.id} for LearningPath with ID = $pathId")
            val headers = DynamicHeaders.fromValue("Location", learningStep.metaUrl)
            (learningStep, headers)
          }
          .handleErrorsOrOk
      }
    }

  def updateLearningStep(): ServerEndpoint[Any, Eff] = endpoint
    .patch
    .summary("Update given learningstep")
    .description("Update the given learningStep")
    .in(pathLearningpathId / "learningsteps" / pathLearningstepId)
    .in(jsonBody[UpdatedLearningStepV2DTO])
    .out(jsonBody[LearningStepV2DTO])
    .errorOut(errorOutputsFor(400, 401, 403, 404, 409, 502))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (pathId, stepId, updatedLearningStep) =>
        updateService
          .updateLearningStepV2(pathId, stepId, updatedLearningStep, user)
          .map(learningStep => {
            logger.info(s"UPDATED LearningStep with ID = $stepId for LearningPath with ID = $pathId")
            learningStep
          })
          .handleErrorsOrOk
      }
    }

  def deleteLearningStepLanguage(): ServerEndpoint[Any, Eff] = endpoint
    .delete
    .summary("Delete given learningstep language")
    .description("Deletes the given learningStep language")
    .in(pathLearningpathId / "learningsteps" / pathLearningstepId / "language" / pathLanguage)
    .out(jsonBody[LearningStepV2DTO])
    .errorOut(errorOutputsFor(400, 401, 403, 404, 422, 502))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (pathId, stepId, language) =>
        updateService
          .deleteLearningStepLanguage(pathId, stepId, language.code, user)
          .map(learningStep => {
            logger.info(
              s"DELETED LearningStep language ${language.code} for LearningStep with ID = $stepId for LearningPath with ID $pathId"
            )
            learningStep
          })
          .handleErrorsOrOk
      }
    }

  private def updatedLearningstepSeqNo: ServerEndpoint[Any, Eff] = endpoint
    .put
    .summary("Store new sequence number for learningstep.")
    .description(
      "Updates the sequence number for the given learningstep. The sequence number of other learningsteps will be affected by this."
    )
    .in(pathLearningpathId / "learningsteps" / pathLearningstepId / "seqNo")
    .in(jsonBody[LearningStepSeqNoDTO])
    .out(jsonBody[LearningStepSeqNoDTO])
    .errorOut(errorOutputsFor(400, 401, 403, 404, 502))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (pathId, stepId, newSeqNo) =>
        updateService.updateSeqNo(pathId, stepId, newSeqNo.seqNo, user).handleErrorsOrOk
      }
    }

  private def updateLearningStepStatus(): ServerEndpoint[Any, Eff] = endpoint
    .put
    .summary("Update status of given learningstep")
    .description("Updates the status of the given learningstep")
    .in(pathLearningpathId / "learningsteps" / pathLearningstepId / "status")
    .in(jsonBody[LearningStepStatusDTO])
    .out(jsonBody[LearningStepV2DTO])
    .errorOut(errorOutputsFor(400, 401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (pathId, stepId, learningStepStatus) =>
        updateService
          .updateLearningStepStatusV2(pathId, stepId, learningStepStatus.status, user)
          .map(learningStep => {
            logger.info(
              s"UPDATED LearningStep with id: $stepId for LearningPath with id: $pathId to STATUS = ${learningStep.status}"
            )
            learningStep
          })
          .handleErrorsOrOk
      }
    }

  private def updateLearningPathStatus(): ServerEndpoint[Any, Eff] = endpoint
    .put
    .summary("Update status of given learningpath")
    .description("Updates the status of the given learningPath")
    .in(pathLearningpathId / "status")
    .in(jsonBody[UpdateLearningPathStatusDTO])
    .out(jsonBody[LearningPathV2DTO])
    .errorOut(errorOutputsFor(400, 403, 404, 500))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (pathId, updateLearningPathStatus) =>
        updateService
          .updateLearningPathStatusV2(
            pathId,
            updateLearningPathStatus.status,
            user,
            props.DefaultLanguage,
            updateLearningPathStatus.message,
          )
          .map { learningPath =>
            logger.info(s"UPDATED status of LearningPath with ID = ${learningPath.id}")
            learningPath
          }
      }
    }

  private def withStatus: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch all learningpaths with specified status")
    .description("Fetch all learningpaths with specified status")
    .in("status" / learningPathStatus)
    .out(jsonBody[List[LearningPathV2DTO]])
    .errorOut(errorOutputsFor(400, 401, 403, 500))
    .withOptionalMyNDLAUserOrTokenUser
    .serverLogicPure { user => status =>
      readService.learningPathWithStatus(status, user).handleErrorsOrOk
    }

  private def getLearningPathExternalStepSamples: ServerEndpoint[Any, Eff] = endpoint
    .get
    .in("external-samples")
    .summary("Fetch a random list of My NDLA learningpaths containing external steps")
    .description(
      "Fetch a random list of My NDLA learningpaths containing external steps. Returns a maximum of 5 learningpaths, each guaranteed to have at least one external step."
    )
    .out(jsonBody[List[LearningPathV2DTO]])
    .errorOut(errorOutputsFor(500))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user => _ =>
      readService.externalLinkSamples(user).handleErrorsOrOk
    }

  private def deleteLearningPathLanguage(): ServerEndpoint[Any, Eff] = endpoint
    .delete
    .summary("Delete the given language of a learning path")
    .description("Delete the given language of a learning path")
    .in(pathLearningpathId / "language" / pathLanguage)
    .out(jsonBody[LearningPathV2DTO])
    .errorOut(errorOutputsFor(400, 404, 422, 500))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (pathId, language) =>
        updateService
          .deleteLearningPathLanguage(pathId, language.code, user)
          .map { lp =>
            logger.info(s"DELETED LearningPath language ${language.code} for LearningPath with ID = $pathId")
            lp
          }
          .handleErrorsOrOk
      }
    }

  private def deleteLearningpath(): ServerEndpoint[Any, Eff] = endpoint
    .delete
    .summary("Delete given learningpath")
    .description("Deletes the given learningPath")
    .in(pathLearningpathId)
    .out(noContent)
    .errorOut(errorOutputsFor(403, 404, 500))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user => pathId =>
      updateService.updateLearningPathStatusV2(pathId, LearningPathStatus.DELETED, user, props.DefaultLanguage) match {
        case Failure(ex) => returnLeftError(ex)
        case Success(_)  =>
          logger.info(s"MARKED LearningPath with ID: $pathId as DELETED")
          ().asRight
      }
    }

  private def deleteLearningStep(): ServerEndpoint[Any, Eff] = endpoint
    .delete
    .summary("Delete given learningstep")
    .description("Deletes the given learningStep")
    .in(pathLearningpathId / "learningsteps" / pathLearningstepId)
    .out(noContent)
    .errorOut(errorOutputsFor(403, 404, 500))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (pathId, stepId) =>
        updateService.updateLearningStepStatusV2(pathId, stepId, StepStatus.DELETED, user) match {
          case Failure(ex) => returnLeftError(ex)
          case Success(_)  =>
            logger.info(s"MARKED LearningStep with id: $stepId for LearningPath with id: $pathId as DELETED")
            ().asRight
        }
      }
    }

  private def getTags: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch all previously used tags in learningpaths")
    .description("Retrieves a list of all previously used tags in learningpaths")
    .in("tags")
    .in(language)
    .in(fallback)
    .out(jsonBody[LearningPathTagsSummaryDTO])
    .errorOut(errorOutputsFor(500))
    .serverLogicPure { case (language, fallback) =>
      readService
        .tags
        .handleErrorsOrOk
        .flatMap(allTags =>
          converterService.asApiLearningPathTagsSummary(allTags, language.code, fallback) match {
            case Some(s) => s.asRight
            case None    => notFoundWithMsg(s"Tags with language '$language' not found").asLeft
          }
        )
    }

  private def getContributors: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch all previously used contributors in learningpaths")
    .description("Retrieves a list of all previously used contributors in learningpaths")
    .in("contributors")
    .out(jsonBody[List[AuthorDTO]])
    .errorOut(errorOutputsFor())
    .serverLogicPure { _ =>
      readService.contributors.handleErrorsOrOk
    }

  private def updateLearningPathTaxonomy(): ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Update taxonomy for specified learningpath")
    .description("Update taxonomy for specified learningpath")
    .in(pathLearningpathId / "update-taxonomy")
    .in(language)
    .in(fallback)
    .in(createResourceIfMissing)
    .out(jsonBody[LearningPathV2DTO])
    .errorOut(errorOutputsFor(403, 404, 500))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { userInfo =>
      { case (pathId, language, fallback, createResourceIfMissing) =>
        updateService
          .updateTaxonomyForLearningPath(pathId, createResourceIfMissing, language.code, fallback, userInfo)
          .handleErrorsOrOk
      }
    }

  private def fetchLearningPathContainingArticle: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch learningpaths containing specified article")
    .description("Fetch learningpaths containing specified article")
    .in("contains-article" / pathArticleId)
    .out(jsonBody[Seq[LearningPathSummaryV2DTO]])
    .errorOut(errorOutputsFor(400, 500))
    .serverLogicPure { articleId =>
      searchService.containsArticle(articleId).handleErrorsOrOk
    }
}
