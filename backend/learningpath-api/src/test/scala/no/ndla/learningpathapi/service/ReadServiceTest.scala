/*
 * Part of NDLA learningpath-api
 * Copyright (C) 2016 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.learningpathapi.service

import no.ndla.common.errors.{AccessDeniedException, NotFoundException}
import no.ndla.common.model.NDLADate
import no.ndla.common.model.domain.learningpath.{
  LearningPath,
  LearningPathStatus,
  LearningStep,
  LearningpathCopyright,
  StepStatus,
  StepType,
  VerificationStatus,
}
import no.ndla.common.model.domain.{Author, ContributorType, Title}
import no.ndla.learningpathapi.{TestData, UnitSuite, UnitTestEnvironment}
import no.ndla.mapping.License
import no.ndla.network.tapir.{Cachable, Vary}
import no.ndla.network.tapir.auth.TokenUser
import no.ndla.tapirtesting.FeideAuthTestData
import no.ndla.testbase.NullSafeMockito.{any, eqTo, when}
import scalikejdbc.DBSession

import scala.util.{Failure, Success}
import no.ndla.common.model.domain.Priority
import no.ndla.learningpathapi.model.api.{LearningPathSavedDTO, LearningPathStatusDTO}
import no.ndla.learningpathapi.model.domain.MyLearningPathsSort

class ReadServiceTest extends UnitSuite with UnitTestEnvironment {
  override implicit lazy val converterService: ConverterService = new ConverterService
  var service: ReadService                                      = scala.compiletime.uninitialized

  val PUBLISHED_ID = 1L
  val PRIVATE_ID   = 2L

  val PUBLISHED_OWNER: TokenUser       = TokenUser("published_owner", Set.empty, None)
  val PRIVATE_OWNER: TokenUser         = TokenUser("private_owner", Set.empty, None)
  val today: NDLADate                  = clock.now()
  val cruz: Author                     = Author(ContributorType.Writer, "Lyin' Ted")
  val license: String                  = License.PublicDomain.toString
  val copyright: LearningpathCopyright = LearningpathCopyright(license, List(cruz))

  val PUBLISHED_LEARNINGPATH: LearningPath = LearningPath(
    id = Some(PUBLISHED_ID),
    revision = Some(1),
    externalId = None,
    isBasedOn = None,
    title = List(Title("Tittel", "nb")),
    introduction = List(),
    description = List(),
    coverPhotoId = None,
    duration = Some(1),
    status = LearningPathStatus.PUBLISHED,
    verificationStatus = VerificationStatus.EXTERNAL,
    created = today,
    lastUpdated = today,
    tags = List(),
    owner = PUBLISHED_OWNER.id,
    copyright = copyright,
    isMyNDLAOwner = false,
    learningsteps = Seq.empty,
    responsible = None,
    comments = Seq.empty,
    priority = Priority.Unspecified,
    revisionMeta = TestData.revisionMetaSeq,
    grepCodes = Seq.empty,
  )

  val PRIVATE_LEARNINGPATH: LearningPath = LearningPath(
    id = Some(PRIVATE_ID),
    revision = Some(1),
    externalId = None,
    isBasedOn = None,
    title = List(Title("Tittel", "nb")),
    introduction = List(),
    description = List(),
    coverPhotoId = None,
    duration = Some(1),
    status = LearningPathStatus.PRIVATE,
    verificationStatus = VerificationStatus.EXTERNAL,
    created = today,
    lastUpdated = today,
    tags = List(),
    owner = PRIVATE_OWNER.id,
    copyright = copyright,
    isMyNDLAOwner = false,
    learningsteps = Seq.empty,
    responsible = None,
    comments = Seq.empty,
    priority = Priority.Unspecified,
    revisionMeta = TestData.revisionMetaSeq,
    grepCodes = Seq.empty,
  )

  val STEP1: LearningStep = LearningStep(
    id = Some(1),
    revision = Some(1),
    externalId = None,
    learningPathId = None,
    seqNo = 1,
    title = List(Title("Tittel", "nb")),
    introduction = List(),
    description = List(),
    embedUrl = List(),
    articleId = None,
    `type` = StepType.TEXT,
    copyright = None,
    created = today,
    lastUpdated = today,
    owner = "me",
    showTitle = true,
    status = StepStatus.ACTIVE,
  )
  val STEP2: LearningStep = LearningStep(
    id = Some(2),
    revision = Some(1),
    externalId = None,
    learningPathId = None,
    seqNo = 2,
    title = List(Title("Tittel", "nb")),
    introduction = List(),
    description = List(),
    embedUrl = List(),
    articleId = None,
    `type` = StepType.TEXT,
    copyright = None,
    created = today,
    lastUpdated = today,
    owner = "me",
    status = StepStatus.ACTIVE,
  )
  val STEP3: LearningStep = LearningStep(
    id = Some(3),
    revision = Some(1),
    externalId = None,
    learningPathId = None,
    seqNo = 3,
    title = List(Title("Tittel", "nb")),
    introduction = List(),
    description = List(),
    embedUrl = List(),
    articleId = None,
    `type` = StepType.TEXT,
    copyright = None,
    created = today,
    lastUpdated = today,
    owner = "me",
    status = StepStatus.ACTIVE,
  )

  override def beforeEach(): Unit = {
    service = new ReadService
    resetMocks()
  }

  test("That withOwnerV2 returns the requested page of the users learningpaths with the total count") {
    when(learningPathRepository.countWithOwner(eqTo(PRIVATE_OWNER.id))(using any[DBSession])).thenReturn(Success(3L))
    when(
      learningPathRepository.withOwner(
        eqTo(PRIVATE_OWNER.id),
        eqTo("nb"),
        eqTo(MyLearningPathsSort.ByCreatedAsc),
        eqTo(2),
        eqTo(2),
      )
    ).thenReturn(Success(List(PRIVATE_LEARNINGPATH)))

    val result = service
      .withOwnerV2(PRIVATE_OWNER.toCombined, "nb", fallback = true, MyLearningPathsSort.ByCreatedAsc, 2, 2)
      .get

    result.totalCount should be(3)
    result.page should be(2)
    result.pageSize should be(2)
    result.results.map(_.id) should be(Seq(PRIVATE_ID))
  }

  test("That withIdV2 returns None when id does not exist") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(Success(None))
    val Failure(ex) =
      service.withIdV2(PUBLISHED_ID, "nb", fallback = false, TokenUser.PublicUser.toCombined): @unchecked
    ex.isInstanceOf[NotFoundException]
  }

  test("That withIdV2 returns a learningPath when the status is PUBLISHED") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(Some(PUBLISHED_LEARNINGPATH))
    )
    val learningPath = service.withIdV2(PUBLISHED_ID, "nb", fallback = false, TokenUser.PublicUser.toCombined)
    assert(learningPath.isSuccess)
    assert(learningPath.get.value.id == PUBLISHED_ID)
    assert(learningPath.get.value.status == LearningPathStatus.PUBLISHED)
    assert(learningPath.get.canBeCached)
    learningPath.get.vary should be(Vary.EndpointDefault)
  }

  test("That withId returns a learningPath when the status is PUBLISHED and user is not the owner") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(Some(PUBLISHED_LEARNINGPATH))
    )
    val learningPath = service.withIdV2(PUBLISHED_ID, "nb", fallback = false, PRIVATE_OWNER.toCombined)
    assert(learningPath.isSuccess)
    assert(learningPath.get.value.id == PUBLISHED_ID)
    assert(learningPath.get.value.status == LearningPathStatus.PUBLISHED)
    assert(learningPath.get.canBeCached)
  }

  test("That withIdV2 is not cachable when the user can edit the learningpath") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(Some(PUBLISHED_LEARNINGPATH))
    )
    val learningPath = service.withIdV2(PUBLISHED_ID, "nb", fallback = false, PUBLISHED_OWNER.toCombined)
    assert(learningPath.get.value.canEdit)
    assert(!learningPath.get.canBeCached)
    learningPath.get.vary should be(Vary.EndpointDefault)
  }

  test("That withIdV2 is not cachable when the user can edit one of the learningsteps") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(Some(PUBLISHED_LEARNINGPATH.copy(learningsteps = Seq(STEP1.copy(owner = PRIVATE_OWNER.id)))))
    )
    val learningPath = service.withIdV2(PUBLISHED_ID, "nb", fallback = false, PRIVATE_OWNER.toCombined)
    assert(!learningPath.get.value.canEdit)
    assert(!learningPath.get.canBeCached)
  }

  test("That withId throws an AccessDeniedException when the status is PRIVATE and no user") {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )
    val Failure(ex) = service.withIdV2(PRIVATE_ID, "nb", fallback = false, TokenUser.PublicUser.toCombined): @unchecked
    ex should be(AccessDeniedException("You do not have access to the requested resource."))
  }

  test("That withId throws an AccessDeniedException when the status is PRIVATE and user is not the owner") {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )
    val Failure(ex) = service.withIdV2(PRIVATE_ID, "nb", fallback = false, PUBLISHED_OWNER.toCombined): @unchecked
    ex should be(AccessDeniedException("You do not have access to the requested resource."))
  }

  test("That withId returns a learningPath when the status is PRIVATE and user is the owner") {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )
    val learningPath = service.withIdV2(PRIVATE_ID, "nb", fallback = false, PRIVATE_OWNER.toCombined)
    assert(learningPath.isSuccess)
    assert(learningPath.get.value.id == PRIVATE_ID)
    assert(learningPath.get.value.status == LearningPathStatus.PRIVATE)
    assert(!learningPath.get.canBeCached)
  }

  test("That statusFor returns None when id does not exist") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(Success(None))
    val Failure(ex) = service.statusFor(PUBLISHED_ID, TokenUser.PublicUser.toCombined): @unchecked
    ex.isInstanceOf[NotFoundException]
  }

  test("That statusFor returns a LearningPathStatus when the status is PUBLISHED") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(Some(PUBLISHED_LEARNINGPATH))
    )
    assertResult(Cachable.yes(LearningPathStatusDTO(status = LearningPathStatus.PUBLISHED))) {
      service.statusFor(PUBLISHED_ID, TokenUser.PublicUser.toCombined).get
    }
  }

  test("That statusFor throws an AccessDeniedException when the status is PRIVATE and no user") {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )

    val Failure(ex) = service.statusFor(2, TokenUser.PublicUser.toCombined): @unchecked
    ex should be(AccessDeniedException("You do not have access to the requested resource."))
  }

  test("That statusFor throws an AccessDeniedException when the status is PRIVATE and user is not the owner") {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )
    val Failure(ex) = service.statusFor(2, PUBLISHED_OWNER.toCombined): @unchecked
    ex should be(AccessDeniedException("You do not have access to the requested resource."))
  }

  test("That statusFor returns a LearningPathStatus when the status is PRIVATE and the user is the owner") {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )
    assertResult(Cachable.no(LearningPathStatusDTO(status = LearningPathStatus.PRIVATE))) {
      service.statusFor(PRIVATE_ID, PRIVATE_OWNER.toCombined).get
    }
  }

  test("That learningstepsFor returns None when the learningPath does not exist") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(Success(None))
    val Failure(ex) = service.learningstepsForWithStatusV2(
      PUBLISHED_ID,
      StepStatus.ACTIVE,
      "nb",
      fallback = false,
      TokenUser.PublicUser.toCombined,
    ): @unchecked
    ex.isInstanceOf[NotFoundException]
  }

  test("That learningstepsFor returns None the learningPath does not have any learningsteps") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(Some(PUBLISHED_LEARNINGPATH))
    )
    when(learningPathRepository.learningStepsFor(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(Success(List()))
    val Failure(ex) = service.learningstepsForWithStatusV2(
      PUBLISHED_ID,
      StepStatus.ACTIVE,
      "nb",
      fallback = false,
      TokenUser.PublicUser.toCombined,
    ): @unchecked
    ex.isInstanceOf[NotFoundException]
  }

  test("That learningstepsFor returns only active steps when specifying status active") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(Some(PUBLISHED_LEARNINGPATH))
    )
    when(learningPathRepository.learningStepsFor(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(List(STEP1, STEP2.copy(status = StepStatus.DELETED), STEP3))
    )
    val learningSteps = service.learningstepsForWithStatusV2(
      PUBLISHED_ID,
      StepStatus.ACTIVE,
      "nb",
      fallback = false,
      TokenUser.PublicUser.toCombined,
    )
    learningSteps.isSuccess should be(true)
    learningSteps.get.value.learningsteps.size should be(2)
    learningSteps.get.value.learningsteps.head.id should equal(STEP1.id.get)
    learningSteps.get.value.learningsteps.last.id should equal(STEP3.id.get)
    learningSteps.get.canBeCached should be(true)
  }

  test("That learningstepsFor returns only deleted steps when specifying status deleted") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(Some(PUBLISHED_LEARNINGPATH))
    )
    when(learningPathRepository.learningStepsFor(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(List(STEP1, STEP2.copy(status = StepStatus.DELETED), STEP3))
    )
    val learningSteps = service.learningstepsForWithStatusV2(
      PUBLISHED_ID,
      StepStatus.DELETED,
      "nb",
      fallback = false,
      TokenUser.PublicUser.toCombined,
    )
    learningSteps.isSuccess should be(true)
    learningSteps.get.value.learningsteps.size should be(1)
    learningSteps.get.value.learningsteps.head.id should equal(STEP2.id.get)
  }

  test("That learningstepsFor throws an AccessDeniedException when the status is PRIVATE and no user") {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )
    val Failure(ex) = service.learningstepsForWithStatusV2(
      PRIVATE_ID,
      StepStatus.ACTIVE,
      "nb",
      fallback = false,
      TokenUser.PublicUser.toCombined,
    ): @unchecked
    ex should be(AccessDeniedException("You do not have access to the requested resource."))
  }

  test("That learningstepsFor throws an AccessDeniedException when the status is PRIVATE and user is not the owner") {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )
    val Failure(ex) = service.learningstepsForWithStatusV2(
      PRIVATE_ID,
      StepStatus.ACTIVE,
      "nb",
      fallback = false,
      PUBLISHED_OWNER.toCombined,
    ): @unchecked
    ex should be(AccessDeniedException("You do not have access to the requested resource."))
  }

  test(
    "That learningstepsFor returns all learningsteps for a learningpath when the status is PRIVATE and the user is the owner"
  ) {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )
    when(learningPathRepository.learningStepsFor(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(List(STEP1, STEP2))
    )
    val learningSteps = service.learningstepsForWithStatusV2(
      PRIVATE_ID,
      StepStatus.ACTIVE,
      "nb",
      fallback = false,
      PRIVATE_OWNER.toCombined,
    )
    learningSteps.get.value.learningsteps.length should be(2)
    learningSteps.get.canBeCached should be(false)
  }

  test("That learningstepV2For returns None when the learningPath does not exist") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(Success(None))
    val Failure(ex) = service.learningstepV2For(
      PUBLISHED_ID,
      STEP1.id.get,
      "nb",
      fallback = false,
      TokenUser.PublicUser.toCombined,
    ): @unchecked
    ex.isInstanceOf[NotFoundException]
  }

  test("That learningstepV2For returns None when the learningStep does not exist") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(Some(PUBLISHED_LEARNINGPATH))
    )
    when(learningPathRepository.learningStepWithId(eqTo(PUBLISHED_ID), eqTo(STEP1.id.get))(using any[DBSession]))
      .thenReturn(Success(None))
    val Failure(ex) = service.learningstepV2For(
      PUBLISHED_ID,
      STEP1.id.get,
      "nb",
      fallback = false,
      TokenUser.PublicUser.toCombined,
    ): @unchecked
    ex.isInstanceOf[NotFoundException]
  }

  test("That learningstepV2For returns the LearningStep when it exists") {
    when(learningPathRepository.withId(eqTo(PUBLISHED_ID))(using any[DBSession])).thenReturn(
      Success(Some(PUBLISHED_LEARNINGPATH))
    )
    when(learningPathRepository.learningStepWithId(eqTo(PUBLISHED_ID), eqTo(STEP1.id.get))(using any[DBSession]))
      .thenReturn(Success(Some(STEP1)))
    val learningStep =
      service.learningstepV2For(PUBLISHED_ID, STEP1.id.get, "nb", fallback = false, TokenUser.PublicUser.toCombined)
    learningStep.get.value.id should be(STEP1.id.get)
    learningStep.get.canBeCached should be(true)
    learningStep.get.vary should be(Vary.EndpointDefault)
  }

  test("That learningstepV2For returns the LearningStep when it exists and status is PRIVATE and user is the owner") {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )
    when(learningPathRepository.learningStepWithId(eqTo(PRIVATE_ID), eqTo(STEP1.id.get))(using any[DBSession]))
      .thenReturn(Success(Some(STEP1)))
    val learningStep =
      service.learningstepV2For(PRIVATE_ID, STEP1.id.get, "nb", fallback = false, PRIVATE_OWNER.toCombined)
    learningStep.get.value.id should be(STEP1.id.get)
    learningStep.get.canBeCached should be(false)
  }

  test("That learningstepV2For throws an AccessDeniedException when the status is PRIVATE and no user") {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )
    val Failure(ex) = service.learningstepV2For(
      PRIVATE_ID,
      STEP1.id.get,
      "nb",
      fallback = false,
      TokenUser.PublicUser.toCombined,
    ): @unchecked
    ex should be(AccessDeniedException("You do not have access to the requested resource."))
  }

  test("That learningstepFor throws an AccessDeniedException when the status is PRIVATE and user is not the owner") {
    when(learningPathRepository.withId(eqTo(PRIVATE_ID))(using any[DBSession])).thenReturn(
      Success(Some(PRIVATE_LEARNINGPATH))
    )
    val Failure(ex) = service.learningstepV2For(
      PRIVATE_ID,
      STEP1.id.get,
      "nb",
      fallback = false,
      PUBLISHED_OWNER.toCombined,
    ): @unchecked
    ex should be(AccessDeniedException("You do not have access to the requested resource."))
  }

  test("That isSaved reports whether the user has saved the learningpath") {
    val feide = FeideAuthTestData.FrankForeleser
    when(learningPathRepository.savedLearningPathIds(eqTo(Seq(PUBLISHED_ID)), eqTo(feide.user.feideId))(using any))
      .thenReturn(Success(Set(PUBLISHED_ID)))
    when(learningPathRepository.savedLearningPathIds(eqTo(Seq(PRIVATE_ID)), eqTo(feide.user.feideId))(using any))
      .thenReturn(Success(Set.empty[Long]))

    service.isSaved(PUBLISHED_ID, feide).get should be(LearningPathSavedDTO(true))
    service.isSaved(PRIVATE_ID, feide).get should be(LearningPathSavedDTO(false))
  }
}
