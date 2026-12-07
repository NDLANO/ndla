/*
 * Part of NDLA myndla-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.myndlaapi.repository

import no.ndla.common.model.NDLADate
import no.ndla.common.model.domain.Title
import no.ndla.common.model.domain.myndla.{MyNDLAUserDocument, UserRole}
import no.ndla.database.{DBMigrator, DBUtility, DataSource}
import no.ndla.database.implicits.*
import no.ndla.myndlaapi.model.api.QuizStatsDTO
import no.ndla.myndlaapi.model.domain.{Quiz, QuizSort}
import no.ndla.myndlaapi.{TestData, TestEnvironment, UnitSuite}
import no.ndla.network.model.{CombinedUserWithMyNDLAUser, FeideIdToken, FeideUserWrapper, OptionalCombinedUser}
import no.ndla.scalatestsuite.DatabaseIntegrationSuite
import scalikejdbc.*

import java.net.Socket
import java.util.UUID
import scala.util.{Success, Try}

class QuizRepositoryTest extends DatabaseIntegrationSuite with UnitSuite with TestEnvironment {
  override lazy val schemaName: String              = s"quizrepotest_${ProcessHandle.current().nn.pid()}"
  override implicit lazy val dataSource: DataSource = testDataSource.get
  override implicit lazy val migrator: DBMigrator   = new DBMigrator
  override implicit lazy val DBUtil: DBUtility      = new DBUtility
  var repository: QuizRepository                    = scala.compiletime.uninitialized
  var userRepo: UserRepository                      = scala.compiletime.uninitialized

  def emptyTestDatabase: Boolean = {
    DBUtil.writeSession(implicit session => {
      sql"delete from saved_quizzes;".execute()(using session)
      sql"delete from quizzes;".execute()(using session)
      sql"delete from my_ndla_users;".execute()(using session)
    })
  }

  def serverIsListening: Boolean = {
    val server = props.MetaServer.unsafeGet
    val port   = props.MetaPort.unsafeGet
    Try(new Socket(server, port)) match {
      case Success(c) =>
        c.close()
        true
      case _ => false
    }
  }

  override def beforeEach(): Unit = {
    repository = new QuizRepository
    userRepo = new UserRepository
    if (serverIsListening) {
      emptyTestDatabase
    }
  }

  override def beforeAll(): Unit = {
    super.beforeAll()
    dataSource.connectToDatabase()
    if (serverIsListening) {
      migrator.migrate()
    }
  }

  private def insertUser(feideId: String)(implicit session: DBSession): Unit = {
    userRepo.reserveFeideIdIfNotExists(feideId)
    userRepo
      .insertUser(
        feideId,
        MyNDLAUserDocument(
          favoriteSubjects = Seq.empty,
          userRole = UserRole.STUDENT,
          lastUpdated = NDLADate.of(2024, 1, 1, 12, 0, 0),
          organization = "NDLA",
          groups = Seq.empty,
          username = feideId,
          displayName = feideId,
          email = s"$feideId@ndla.no",
          arenaEnabled = false,
        ),
      )
      .get: Unit
  }

  test("that getByOwner sorts by created and paginates") {
    implicit val session: DBSession = DBUtil.autoSession

    def quizCreatedAt(day: Int) = TestData
      .publicQuiz(TestData.singleChoiceQuestion)
      .copy(id = UUID.randomUUID().nn, created = NDLADate.of(2024, 1, day, 12, 0, 0))

    val oldest = quizCreatedAt(1)
    val middle = quizCreatedAt(2)
    val newest = quizCreatedAt(3)
    val other  = quizCreatedAt(4)

    repository.insert("owner1", middle).get
    repository.insert("owner1", newest).get
    repository.insert("owner1", oldest).get
    repository.insert("owner2", other).get

    repository.getByOwner("owner1", 10, 1, QuizSort.ByCreatedDesc, "nb").get.map(_.id) should
      be(List(newest.id, middle.id, oldest.id))
    repository.getByOwner("owner1", 10, 1, QuizSort.ByCreatedAsc, "nb").get.map(_.id) should
      be(List(oldest.id, middle.id, newest.id))
    repository.getByOwner("owner1", 2, 2, QuizSort.ByCreatedDesc, "nb").get.map(_.id) should be(List(oldest.id))
  }

  test("that getSavedByUser sorts by when the quiz was saved") {
    implicit val session: DBSession = DBUtil.autoSession

    def newQuiz()                                         = TestData.publicQuiz(TestData.singleChoiceQuestion).copy(id = UUID.randomUUID().nn)
    def saveQuizAt(quiz: Quiz, feideId: String, day: Int) = {
      repository.saveQuiz(quiz.id, feideId).get
      val saved = NDLADate.of(2024, 1, day, 12, 0, 0)
      tsql"update saved_quizzes set created = $saved where quiz_id = ${quiz.id} and feide_id = $feideId"
        .update()
        .get: Unit
    }

    val first  = newQuiz()
    val second = newQuiz()
    val third  = newQuiz()
    Seq(first, second, third).foreach(repository.insert("owner1", _).get)
    insertUser("viewer1")
    insertUser("viewer2")

    saveQuizAt(second, "viewer1", 2)
    saveQuizAt(third, "viewer1", 3)
    saveQuizAt(first, "viewer1", 1)
    saveQuizAt(third, "viewer2", 4)

    repository.getSavedByUser("viewer1", 10, 1, QuizSort.ByCreatedDesc, "nb").get.map(_.id) should
      be(List(third.id, second.id, first.id))
    repository.getSavedByUser("viewer1", 10, 1, QuizSort.ByCreatedAsc, "nb").get.map(_.id) should
      be(List(first.id, second.id, third.id))
    repository.getSavedByUser("viewer1", 2, 2, QuizSort.ByCreatedDesc, "nb").get.map(_.id) should be(List(first.id))
    repository.countSavedByUser("viewer1").get should be(3)
  }

  test("that getByOwner sorts by title in the requested language with Norwegian collation") {
    implicit val session: DBSession = DBUtil.autoSession

    def quizTitled(titles: Title*) = TestData
      .publicQuiz(TestData.singleChoiceQuestion)
      .copy(id = UUID.randomUUID().nn, title = titles)

    val aa     = quizTitled(Title("Åpen", "nb"))
    val zebra  = quizTitled(Title("zebra", "nb"))
    val oyster = quizTitled(Title("Østers", "nb"))
    val bird   = quizTitled(Title("Bird", "en"), Title("Zzz", "nb"))
    val apple  = quizTitled(Title("Apple", "en"))

    Seq(aa, zebra, oyster, bird, apple).foreach(repository.insert("owner1", _).get)

    repository.getByOwner("owner1", 10, 1, QuizSort.ByTitleAsc, "nb").get.map(_.id) should
      be(List(apple.id, zebra.id, bird.id, oyster.id, aa.id))
    repository.getByOwner("owner1", 10, 1, QuizSort.ByTitleDesc, "nb").get.map(_.id) should
      be(List(aa.id, oyster.id, bird.id, zebra.id, apple.id))
    repository.getByOwner("owner1", 10, 1, QuizSort.ByTitleAsc, "en").get.map(_.id) should
      be(List(apple.id, bird.id, zebra.id, oyster.id, aa.id))
    repository.getByOwner("owner1", 2, 2, QuizSort.ByTitleAsc, "nb").get.map(_.id) should be(List(bird.id, oyster.id))
  }

  test("that getSavedByUser sorts by title") {
    implicit val session: DBSession = DBUtil.autoSession

    def quizTitled(title: String) = TestData
      .publicQuiz(TestData.singleChoiceQuestion)
      .copy(id = UUID.randomUUID().nn, title = Seq(Title(title, "nb")))

    val first  = quizTitled("Alfa")
    val second = quizTitled("bravo")
    val third  = quizTitled("Æble")
    Seq(third, first, second).foreach(repository.insert("owner1", _).get)
    insertUser("viewer1")
    Seq(second, third, first).foreach(quiz => repository.saveQuiz(quiz.id, "viewer1").get)

    repository.getSavedByUser("viewer1", 10, 1, QuizSort.ByTitleAsc, "nb").get.map(_.id) should
      be(List(first.id, second.id, third.id))
    repository.getSavedByUser("viewer1", 10, 1, QuizSort.ByTitleDesc, "nb").get.map(_.id) should
      be(List(third.id, second.id, first.id))
  }

  test("that saved quizzes are left out when the user can no longer view them") {
    implicit val session: DBSession = DBUtil.autoSession

    val public        = TestData.publicQuiz(TestData.singleChoiceQuestion).copy(id = UUID.randomUUID().nn)
    val privateOwn    = TestData.privateQuiz.copy(id = UUID.randomUUID().nn)
    val privateOthers = TestData.privateQuiz.copy(id = UUID.randomUUID().nn)
    repository.insert("owner1", public).get
    repository.insert("viewer1", privateOwn).get
    repository.insert("owner1", privateOthers).get
    insertUser("viewer1")
    Seq(public, privateOwn, privateOthers).foreach(quiz => repository.saveQuiz(quiz.id, "viewer1").get)

    repository.getSavedByUser("viewer1", 10, 1, QuizSort.ByCreatedDesc, "nb").get.map(_.id).toSet should
      be(Set(public.id, privateOwn.id))
    repository.countSavedByUser("viewer1").get should be(2)
  }

  test("that savedQuizIds returns the ids of the given quizzes the user has saved") {
    implicit val session: DBSession = DBUtil.autoSession

    val saved   = TestData.publicQuiz(TestData.singleChoiceQuestion).copy(id = UUID.randomUUID().nn)
    val unsaved = TestData.publicQuiz(TestData.singleChoiceQuestion).copy(id = UUID.randomUUID().nn)
    repository.insert("owner1", saved).get
    repository.insert("owner1", unsaved).get
    insertUser("viewer1")
    repository.saveQuiz(saved.id, "viewer1").get

    val viewer = CombinedUserWithMyNDLAUser(
      tokenUser = None,
      feideUser = FeideUserWrapper(TestData.emptyMyNDLAUser.copy(feideId = "viewer1"), mock[FeideIdToken]),
    )
    val anonymous = OptionalCombinedUser(tokenUser = None, myndlaUser = None)

    repository.savedQuizIds(Seq(saved.id, unsaved.id), viewer).get should be(Set(saved.id))
    repository.savedQuizIds(Seq.empty, viewer).get should be(Set.empty)
    repository.savedQuizIds(Seq(saved.id), anonymous).get should be(Set.empty)
  }

  test("that getStats returns zeroes for an empty database") {
    implicit val session: DBSession = DBUtil.autoSession
    repository.getStats.get should be(QuizStatsDTO(0, 0, 0, 0, 0, 0, 0, 0))
  }

  test("that getStats counts completed quizzes and total completions") {
    implicit val session: DBSession = DBUtil.autoSession

    val quiz1 = TestData.publicQuiz(TestData.singleChoiceQuestion).copy(id = UUID.randomUUID().nn)
    val quiz2 = TestData.publicQuiz(TestData.singleChoiceQuestion).copy(id = UUID.randomUUID().nn)
    val quiz3 = TestData.privateQuiz.copy(id = UUID.randomUUID().nn)

    repository.insert("owner1", quiz1).get
    repository.insert("owner1", quiz2).get
    repository.insert("owner1", quiz3).get

    repository.incrementCompletedCount(quiz1.id).get
    repository.incrementCompletedCount(quiz1.id).get
    repository.incrementCompletedCount(quiz2.id).get

    val stats = repository.getStats.get
    stats.completed should be(2)
    stats.completions should be(3)
  }

  test("that getStats counts quizzes and saved quizzes") {
    implicit val session: DBSession = DBUtil.autoSession

    val public1 = TestData.publicQuiz(TestData.singleChoiceQuestion).copy(id = UUID.randomUUID().nn)
    val public2 = TestData.publicQuiz(TestData.singleChoiceQuestion).copy(id = UUID.randomUUID().nn)
    val priv    = TestData.privateQuiz.copy(id = UUID.randomUUID().nn)

    repository.insert("owner1", public1).get
    repository.insert("owner1", public2).get
    repository.insert("owner2", priv).get

    insertUser("student1")
    insertUser("student2")

    repository.saveQuiz(public1.id, "student1").get
    repository.saveQuiz(public2.id, "student1").get
    repository.saveQuiz(public1.id, "student2").get

    repository.getStats.get should be(
      QuizStatsDTO(
        total = 3,
        publicQuizzes = 2,
        saved = 3,
        completed = 0,
        completions = 0,
        distinctSaved = 2,
        usersWithQuizzes = 2,
        usersWithSavedQuizzes = 2,
      )
    )
  }
}
