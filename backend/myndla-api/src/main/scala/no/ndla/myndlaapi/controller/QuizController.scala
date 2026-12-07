/*
 * Part of NDLA myndla-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.myndlaapi.controller

import no.ndla.common.model.api.LanguageCode
import no.ndla.language.Language
import no.ndla.myndlaapi.model.api.*
import no.ndla.myndlaapi.model.domain.{QuizSort, QuizStatus}
import no.ndla.myndlaapi.service.{QuizReadService, QuizWriteService}
import no.ndla.network.tapir.NoNullJsonPrinter.jsonBody
import no.ndla.network.tapir.TapirUtil.errorOutputsFor
import no.ndla.network.model.{CombinedUserWithMyNDLAUser, FeideUserWrapper}
import no.ndla.network.tapir.auth.{CombinedAuth, FeideAuth}
import no.ndla.network.tapir.TapirController
import sttp.model.StatusCode
import sttp.tapir.*
import sttp.tapir.codec.enumeratum.*
import sttp.tapir.generic.auto.*
import sttp.tapir.server.ServerEndpoint

import java.util.UUID

class QuizController(using
    quizReadService: QuizReadService,
    quizWriteService: QuizWriteService,
    combinedAuth: CombinedAuth,
    feideAuth: FeideAuth,
    errorHandling: ControllerErrorHandling,
) extends TapirController {

  override val serviceName: String         = "quiz"
  override val prefix: EndpointInput[Unit] = "myndla-api" / "v1" / serviceName

  private val language = query[LanguageCode]("language")
    .description("The ISO 639-1 language code for the response.")
    .default(LanguageCode(Language.AllLanguages))

  // Saved quizzes reference my_ndla_users, so only Feide users can save them
  extension (feide: FeideUserWrapper)
    private def toCombined = CombinedUserWithMyNDLAUser(None, feide)

  private val pathQuizId     = path[UUID]("quiz-id").description("The UUID of the quiz")
  private val pathQuestionId = path[UUID]("question-id").description("Id of the question")
  private val pathQuizStatus = path[QuizStatus]("status").description("New status of the quiz")
  private val pageSize       = query[Int]("pageSize")
    .description("Number of results per page")
    .default(10)
    .validate(Validator.min(0))
  private val page = query[Int]("page").description("Page number").default(1).validate(Validator.min(1))
  private val sort = query[Option[QuizSort]]("sort").description(
    s"Sort order of the results. Supported values: ${QuizSort.all.mkString(", ")}. Defaults to ${QuizSort.ByCreatedDesc.entryName}."
  )
  private val savedSort = query[Option[QuizSort]]("sort").description(
    s"Sort order of the results. The created sorts are by when the quiz was saved. Supported values: ${QuizSort.all.mkString(", ")}. Defaults to ${QuizSort.ByCreatedDesc.entryName}."
  )

  override val endpoints: List[ServerEndpoint[Any, Eff]] = List(
    listQuizzes,
    listSavedQuizzes,
    getQuiz,
    createQuiz,
    updateQuiz,
    updateQuizStatus,
    deleteQuiz,
    cloneQuiz,
    saveQuiz,
    unsaveQuiz,
    addQuestion,
    updateQuestion,
    deleteQuestion,
    checkAnswer,
    checkQuiz,
  )

  private def listQuizzes: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("List the quizzes owned by the authenticated user")
    .description("List the quizzes owned by the authenticated user")
    .in(language)
    .in(pageSize)
    .in(page)
    .in(sort)
    .out(jsonBody[QuizSearchResultDTO])
    .errorOut(errorOutputsFor(400, 401, 403))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { feide =>
      { case (lang, ps, p, s) =>
        quizReadService.search(feide, lang.code, ps, p, s.getOrElse(QuizSort.ByCreatedDesc)).handleErrorsOrOk
      }
    }

  private def listSavedQuizzes: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("List quizzes the authenticated user has saved")
    .description("List quizzes the authenticated user has saved")
    .in("saved")
    .in(language)
    .in(pageSize)
    .in(page)
    .in(savedSort)
    .out(jsonBody[QuizSearchResultDTO])
    .errorOut(errorOutputsFor(400, 401, 403))
    .withFeideUser
    .serverLogicPure { feide =>
      { case (lang, ps, p, s) =>
        quizReadService
          .savedQuizzes(feide.toCombined, lang.code, ps, p, s.getOrElse(QuizSort.ByCreatedDesc))
          .handleErrorsOrOk
      }
    }

  private def getQuiz: ServerEndpoint[Any, Eff] = endpoint
    .get
    .summary("Fetch a quiz by id")
    .description("Fetch a quiz. Correct answers are only included for the owner or NDLA employees.")
    .in(pathQuizId)
    .in(language)
    .out(jsonBody[QuizDTO])
    .errorOut(errorOutputsFor(404))
    .withOptionalMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (id, lang) =>
        quizReadService.withId(id, lang.code, user).handleErrorsOrOk
      }
    }

  private def createQuiz: ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Create a new quiz")
    .description("Create a new quiz owned by the authenticated user")
    .in(language)
    .in(jsonBody[NewQuizDTO])
    .out(jsonBody[QuizDTO])
    .out(statusCode(StatusCode.Created))
    .errorOut(errorOutputsFor(400, 401, 403))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { feide =>
      { case (lang, dto) =>
        quizWriteService.newQuiz(dto, feide, lang.code).handleErrorsOrOk
      }
    }

  private def updateQuiz: ServerEndpoint[Any, Eff] = endpoint
    .put
    .summary("Update an existing quiz")
    .description("Update an existing quiz owned by the authenticated user")
    .in(pathQuizId)
    .in(language)
    .in(jsonBody[UpdatedQuizDTO])
    .out(jsonBody[QuizDTO])
    .errorOut(errorOutputsFor(400, 401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { feide =>
      { case (id, lang, dto) =>
        quizWriteService.updateQuiz(id, dto, feide, lang.code).handleErrorsOrOk
      }
    }

  private def updateQuizStatus: ServerEndpoint[Any, Eff] = endpoint
    .put
    .summary("Update quiz status")
    .description("Toggle a quiz owned by the authenticated user between PRIVATE and PUBLIC")
    .in(pathQuizId / "status" / pathQuizStatus)
    .in(language)
    .out(jsonBody[QuizDTO])
    .errorOut(errorOutputsFor(400, 401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { feide =>
      { case (id, status, lang) =>
        quizWriteService.updateStatus(id, status, feide, lang.code).handleErrorsOrOk
      }
    }

  private def deleteQuiz: ServerEndpoint[Any, Eff] = endpoint
    .delete
    .summary("Delete a quiz")
    .description("Delete a quiz owned by the authenticated user")
    .in(pathQuizId)
    .out(statusCode(StatusCode.NoContent))
    .errorOut(errorOutputsFor(401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { feide => id =>
      quizWriteService.deleteQuiz(id, feide).handleErrorsOrOk
    }

  private def cloneQuiz: ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Clone an existing quiz")
    .description("Clone an existing quiz")
    .in(pathQuizId / "clone")
    .in(language)
    .out(jsonBody[QuizDTO])
    .errorOut(errorOutputsFor(400, 401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { feide =>
      { case (id, lang) =>
        quizWriteService.cloneQuiz(id, feide, lang.code).handleErrorsOrOk
      }
    }

  private def saveQuiz: ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Save a quiz")
    .description("Save a viewable quiz to the authenticated user's saved quizzes")
    .in(pathQuizId / "save")
    .out(noContent)
    .errorOut(errorOutputsFor(400, 401, 403, 404))
    .withFeideUser
    .serverLogicPure { feide => id =>
      quizWriteService.saveQuiz(id, feide.toCombined).handleErrorsOrOk
    }

  private def unsaveQuiz: ServerEndpoint[Any, Eff] = endpoint
    .delete
    .summary("Remove a saved quiz")
    .description("Remove a quiz from the authenticated user's saved quizzes")
    .in(pathQuizId / "save")
    .out(noContent)
    .errorOut(errorOutputsFor(401, 403))
    .withFeideUser
    .serverLogicPure { feide => id =>
      quizWriteService.unsaveQuiz(id, feide.toCombined).handleErrorsOrOk
    }

  private def addQuestion: ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Add a question to a quiz")
    .description("Add a question to a quiz owned by the authenticated user")
    .in(pathQuizId / "questions")
    .in(language)
    .in(jsonBody[NewQuestionDTO])
    .out(jsonBody[QuizDTO])
    .out(statusCode(StatusCode.Created))
    .errorOut(errorOutputsFor(400, 401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { feide =>
      { case (quizId, lang, dto) =>
        quizWriteService.newQuestion(quizId, dto, feide, lang.code).handleErrorsOrOk
      }
    }

  private def updateQuestion: ServerEndpoint[Any, Eff] = endpoint
    .put
    .summary("Update a question")
    .description("Update a question in a quiz owned by the authenticated user")
    .in(pathQuizId / "questions" / pathQuestionId)
    .in(language)
    .in(jsonBody[UpdatedQuestionDTO])
    .out(jsonBody[QuizDTO])
    .errorOut(errorOutputsFor(400, 401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { feide =>
      { case (quizId, questionId, lang, dto) =>
        quizWriteService.updateQuestion(quizId, questionId, dto, feide, lang.code).handleErrorsOrOk
      }
    }

  private def deleteQuestion: ServerEndpoint[Any, Eff] = endpoint
    .delete
    .summary("Delete a question from a quiz")
    .description("Delete a question from a quiz owned by the authenticated user")
    .in(pathQuizId / "questions" / pathQuestionId)
    .in(language)
    .out(jsonBody[QuizDTO])
    .errorOut(errorOutputsFor(401, 403, 404))
    .withRequiredMyNDLAUserOrTokenUser
    .serverLogicPure { feide =>
      { case (quizId, questionId, lang) =>
        quizWriteService.deleteQuestion(quizId, questionId, feide, lang.code).handleErrorsOrOk
      }
    }

  private def checkAnswer: ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Check a single question answer")
    .description(
      "Evaluates a single answer against the correct solution. Works on public quizzes, or private quizzes belonging to the caller."
    )
    .in(pathQuizId / "check-answer")
    .in(jsonBody[QuestionAnswerDTO])
    .out(jsonBody[QuestionResultDTO])
    .errorOut(errorOutputsFor(400, 404))
    .withOptionalMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (quizId, dto) =>
        quizReadService.checkAnswer(quizId, dto, user).handleErrorsOrOk
      }
    }

  private def checkQuiz: ServerEndpoint[Any, Eff] = endpoint
    .post
    .summary("Check all answers for a quiz")
    .description(
      "Evaluates a full set of answers. Works on public quizzes, or private quizzes belonging to the caller."
    )
    .in(pathQuizId / "check-quiz")
    .in(jsonBody[CheckQuizDTO])
    .out(jsonBody[QuizResultDTO])
    .errorOut(errorOutputsFor(400, 404))
    .withOptionalMyNDLAUserOrTokenUser
    .serverLogicPure { user =>
      { case (quizId, dto) =>
        quizReadService.checkQuiz(quizId, dto, user).handleErrorsOrOk
      }
    }
}
