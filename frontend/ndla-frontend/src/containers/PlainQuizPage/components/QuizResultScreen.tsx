/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ArrowDownShortLine, CheckLine, CloseLine, SubtractLine } from "@ndla/icons";
import {
  AccordionItem,
  AccordionItemContent,
  AccordionItemIndicator,
  AccordionItemTrigger,
  AccordionRoot,
  Button,
  CheckboxControl,
  CheckboxHiddenInput,
  CheckboxIndicator,
  CheckboxRoot,
  Heading,
  MessageBox,
  Text,
} from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { partition } from "@ndla/util";
import { type ReactElement, useEffect, useId, useRef } from "react";
import { Trans, useTranslation } from "react-i18next";
import { parseSimpleRichText } from "../../../components/RichTextEditor/parseSimpleRichText";
import { QUIZ_NEUTER_ONE, QUIZ_NUMBER_WORDS } from "../../../constants";
import type { GQLCheckQuizMutation, GQLQuizFragment } from "../../../graphqlTypes";
import type { LocaleType } from "../../../interfaces";
import {
  Confetti,
  FairAnimation,
  HurraAnimation,
  KvissAnimation,
  VisskAnimation,
} from "./animations/QuizResultAnimation";

type QuizQuestion = GQLQuizFragment["questions"][number];
type QuestionResult = GQLCheckQuizMutation["checkQuiz"]["results"][number];

const Wrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "medium",
    width: "full",
    maxWidth: "surface.pageMax",
    textAlign: "center",
  },
});

const ResultPanel = styled("div", {
  base: {
    position: "relative",
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "medium",
    width: "full",
    desktop: {
      padding: "xlarge",
      backgroundColor: "background.default",
    },
  },
  variants: {
    overflow: {
      hidden: {
        overflow: "hidden",
      },
    },
  },
});

const ResultSummary = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "medium",
    width: "full",
    maxWidth: "surface.pageMax",
    textAlign: "center",
    paddingBlock: "xxlarge",
    paddingInline: "medium",
    desktop: {
      padding: "xlarge",
      backgroundColor: "background.default",
      borderRadius: "xsmall",
    },
  },
  variants: {
    overflow: {
      hidden: {
        overflow: "hidden",
      },
    },
  },
});

const FeedbackContainer = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "xxsmall",
  },
});

const SummaryRoot = styled(AccordionRoot, {
  base: {
    width: "full",
    textAlign: "start",
    backgroundColor: "background.default",
    borderRadius: "xsmall",
  },
});

const SummaryContent = styled(AccordionItemContent, {
  base: {
    paddingBlockStart: "small",
    paddingBlockEnd: "medium",
    paddingInline: "medium",
  },
});

const QuestionResultRow = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xsmall",
    paddingBlock: "medium",
  },
});

const QuestionResultText = styled("div", {
  base: {
    minWidth: "0",
    display: "flex",
    flexDirection: "column",
    gap: "3xsmall",
  },
});

const QuestionResultHeader = styled("div", {
  base: {
    display: "flex",
    alignItems: "center",
    gap: "xsmall",
  },
});

const StatusIcon = styled("div", {
  base: {
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    flexShrink: "0",
    width: "large",
    height: "large",
    borderRadius: "half",
  },
  variants: {
    status: {
      correct: {
        backgroundColor: "surface.successSubtle",
        color: "surface.brand.3.strong",
      },
      incorrect: {
        backgroundColor: "surface.errorSubtle",
        color: "primary",
      },
      partial: {
        backgroundColor: "surface.warningSubtle",
        color: "icon.default",
      },
    },
  },
});

const AlternativesList = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "3xsmall",
  },
});

const AlternativeRow = styled(CheckboxRoot, {
  base: {
    display: "flex",
    alignItems: "center",
    gap: "xxsmall",
    width: "full",
    padding: "xsmall",
    borderRadius: "xsmall",
    border: "1px solid",
    borderColor: "stroke.subtle",
    backgroundColor: "background.default",
    pointerEvents: "none",
  },
});

const AlternativeText = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "4xsmall",
  },
});

const numberToWord = (locale: LocaleType, form: "common" | "neuter", count: number): string =>
  form === "neuter" && count === 1 ? QUIZ_NEUTER_ONE[locale] : (QUIZ_NUMBER_WORDS[locale][count] ?? String(count));

const capitalize = (text: string): string => text.charAt(0).toUpperCase() + text.slice(1);

type QuestionStatus = "correct" | "incorrect" | "partial";

const getQuestionStatus = (
  questionResult: QuestionResult,
  isMultiChoice: boolean,
  answerIds: string[],
): QuestionStatus => {
  if (questionResult.isCorrect) return "correct";
  if (!isMultiChoice) return "incorrect";
  const correctIds = new Set(questionResult.correctAlternativeIds);
  const selectedSomeCorrect = answerIds.some((id) => correctIds.has(id));
  return selectedSomeCorrect ? "partial" : "incorrect";
};

interface Props {
  quizTitle: string;
  session: QuizQuestion[];
  answers: Record<string, string[]>;
  result: GQLCheckQuizMutation["checkQuiz"];
  randomOrder?: boolean;
  wantsSubset?: boolean;
  onRetry: () => void;
}

type ScoreTier = "perfect" | "good" | "fair" | "poor";

const getScoreTier = (correctCount: number, total: number): ScoreTier => {
  if (total > 0 && correctCount === total) return "perfect";
  if (total === 0) return "poor";
  const percentage = (correctCount / total) * 100;
  if (percentage >= 50) return "good";
  if (percentage >= 25) return "fair";
  return "poor";
};

const RESULT_ANIMATION: Record<ScoreTier, () => ReactElement> = {
  perfect: HurraAnimation,
  good: KvissAnimation,
  fair: FairAnimation,
  poor: VisskAnimation,
};

const RESULT_HEADING_KEY = {
  perfect: "myNdla.quiz.take.result.headingPerfect",
  good: "myNdla.quiz.take.result.heading",
  fair: "myNdla.quiz.take.result.headingFair",
  poor: "myNdla.quiz.take.result.headingLow",
} as const satisfies Record<ScoreTier, string>;

export const QuizResultScreen = ({ session, answers, result, randomOrder, wantsSubset, onRetry }: Props) => {
  const { t } = useTranslation();
  const correctCount = result.results.filter((questionResult) => questionResult.isCorrect).length;
  const total = result.results.length;
  const scoreTier = getScoreTier(correctCount, total);
  const ResultAnimation = RESULT_ANIMATION[scoreTier];
  const headingRef = useRef<HTMLHeadingElement>(null);
  const scoreId = useId();

  useEffect(() => {
    headingRef.current?.focus();
  }, []);

  return (
    <Wrapper>
      <ResultPanel overflow={scoreTier === "perfect" ? "hidden" : undefined}>
        {scoreTier === "perfect" && <Confetti />}
        <ResultSummary overflow={scoreTier === "good" ? "hidden" : undefined}>
          <ResultAnimation />
          <FeedbackContainer>
            <Heading
              textStyle="title.large"
              fontWeight="bold"
              tabIndex={-1}
              ref={headingRef}
              aria-describedby={scoreId}
            >
              {t(RESULT_HEADING_KEY[scoreTier])}
            </Heading>
            <Text textStyle="body.large" id={scoreId}>
              {t("myNdla.quiz.take.result.score", {
                correct: correctCount,
                total,
              })}
            </Text>
          </FeedbackContainer>
        </ResultSummary>
        <Button variant="tertiary" onClick={onRetry} css={{ desktop: { display: "none" } }}>
          {t("myNdla.quiz.take.result.retry")}
        </Button>
        <Button variant="secondary" onClick={onRetry} css={{ display: "none", desktop: { display: "inline-flex" } }}>
          {t("myNdla.quiz.take.result.retry")}
        </Button>
      </ResultPanel>
      <SummaryRoot multiple>
        <AccordionItem value="summary">
          <Heading asChild consumeCss textStyle="label.small" fontWeight="bold">
            <h2>
              <AccordionItemTrigger>
                {t("myNdla.quiz.take.result.summaryTitle")}
                <AccordionItemIndicator asChild>
                  <ArrowDownShortLine />
                </AccordionItemIndicator>
              </AccordionItemTrigger>
            </h2>
          </Heading>
          <SummaryContent>
            {(!!randomOrder || !!wantsSubset) && (
              <MessageBox variant="info">{t("myNdla.quiz.take.result.randomOrderNotice")}</MessageBox>
            )}
            {session.map((question, index) => {
              const questionResult = result.results.find((r) => r.questionId === question.id);
              if (!questionResult) return null;
              const isMultiChoice = question.questionType === "MULTI_CHOICE";
              const status = getQuestionStatus(questionResult, isMultiChoice, answers[question.id] ?? []);
              return (
                <QuestionResultRow key={question.id}>
                  <QuestionResultHeader>
                    <StatusIcon status={status}>
                      {status === "correct" ? <CheckLine /> : status === "incorrect" ? <CloseLine /> : <SubtractLine />}
                    </StatusIcon>
                    <QuestionResultText>
                      <Text textStyle="label.small" fontWeight="bold">
                        {index + 1}. {parseSimpleRichText(question.title)}
                      </Text>
                      {isMultiChoice ? (
                        <Text textStyle="label.small" color="text.subtle">
                          {t("myNdla.quiz.take.multipleChoiceHint")}
                        </Text>
                      ) : (
                        <QuestionAnswerText
                          question={question}
                          answerIds={answers[question.id] ?? []}
                          questionResult={questionResult}
                        />
                      )}
                    </QuestionResultText>
                  </QuestionResultHeader>
                  {!!isMultiChoice && (
                    <MultiChoiceBreakdown
                      question={question}
                      answerIds={answers[question.id] ?? []}
                      questionResult={questionResult}
                    />
                  )}
                </QuestionResultRow>
              );
            })}
          </SummaryContent>
        </AccordionItem>
      </SummaryRoot>
    </Wrapper>
  );
};

const QuestionAnswerText = ({
  question,
  answerIds,
  questionResult,
}: {
  question: QuizQuestion;
  answerIds: string[];
  questionResult: QuestionResult;
}) => {
  const answerText = question.alternatives.find((alt) => alt.id === answerIds[0])?.text;
  const correctText = question.alternatives.find((alt) => alt.id === questionResult.correctAlternativeIds[0])?.text;

  if (questionResult.isCorrect) {
    return (
      <Text textStyle="label.small" color="text.subtle">
        <Trans
          i18nKey="myNdla.quiz.take.result.correctAnswer"
          components={{ answer: <SimpleRichText html={correctText ?? answerText ?? ""} /> }}
        />
      </Text>
    );
  }

  return (
    <>
      {answerText !== undefined && (
        <Text textStyle="label.small" color="text.subtle">
          <Trans
            i18nKey="myNdla.quiz.take.result.wrongAnswer"
            components={{ answer: <SimpleRichText html={answerText} /> }}
          />
        </Text>
      )}
      {!!correctText && (
        <Text textStyle="label.small" fontWeight="bold">
          <Trans
            i18nKey="myNdla.quiz.take.result.correctAnswer"
            components={{ answer: <SimpleRichText html={correctText} /> }}
          />
        </Text>
      )}
    </>
  );
};

const SimpleRichText = ({ html }: { html: string }) => <>{parseSimpleRichText(html)}</>;

const MultiChoiceBreakdown = ({
  question,
  answerIds,
  questionResult,
}: {
  question: QuizQuestion;
  answerIds: string[];
  questionResult: QuestionResult;
}) => {
  const { t, i18n } = useTranslation();
  const correctIds = new Set(questionResult.correctAlternativeIds);
  const selectedIds = new Set(answerIds);

  const selectedCorrect = answerIds.filter((id) => correctIds.has(id)).length;
  const selectedIncorrect = answerIds.filter((id) => !correctIds.has(id)).length;
  const missing = correctIds.size - selectedCorrect;
  const [rightAlternatives, wrongAlternatives] = partition(
    question.alternatives,
    (alt) => selectedIds.has(alt.id) === correctIds.has(alt.id),
  );
  const rightCount = rightAlternatives.length;
  const wrongCount = wrongAlternatives.length;
  const isAllCorrect = questionResult.isCorrect;
  const isAllIncorrect = !isAllCorrect && selectedCorrect === 0 && selectedIncorrect > 0;
  const isPartial = !isAllCorrect && !isAllIncorrect && (selectedCorrect > 0 || selectedIncorrect > 0);

  return (
    <>
      <AlternativesList>
        {question.alternatives.map((alt) => {
          const isSelected = selectedIds.has(alt.id);
          const isCorrectAlt = correctIds.has(alt.id);
          const isRight = isSelected === isCorrectAlt;
          const subtitleKey = isSelected
            ? isCorrectAlt
              ? "myNdla.quiz.take.result.yourAnswerCorrect"
              : "myNdla.quiz.take.result.yourAnswerIncorrect"
            : isCorrectAlt
              ? "myNdla.quiz.take.result.correctNotSelected"
              : "myNdla.quiz.take.result.notSelectedIncorrect";
          return (
            <AlternativeRow key={alt.id} checked={isSelected} readOnly>
              <CheckboxControl>
                <CheckboxIndicator asChild>
                  <CheckLine />
                </CheckboxIndicator>
              </CheckboxControl>
              <AlternativeText>
                <Text textStyle="body.small">{parseSimpleRichText(alt.text)}</Text>
                <Text textStyle="label.xsmall" color="text.subtle">
                  {t(subtitleKey)}
                </Text>
              </AlternativeText>
              <StatusIcon status={isRight ? "correct" : "incorrect"} css={{ marginInlineStart: "auto" }}>
                {isRight ? <CheckLine /> : <CloseLine />}
              </StatusIcon>
              <CheckboxHiddenInput />
            </AlternativeRow>
          );
        })}
      </AlternativesList>
      {!!isAllCorrect && <MessageBox variant="success">{t("myNdla.quiz.take.result.allCorrectFeedback")}</MessageBox>}
      {!!isAllIncorrect && <MessageBox variant="error">{t("myNdla.quiz.take.result.allIncorrectFeedback")}</MessageBox>}
      {!!isPartial && !selectedIncorrect && (
        <MessageBox variant="warning">
          {t("myNdla.quiz.take.result.partialNoIncorrectFeedback", {
            count: rightCount,
            correct: numberToWord(i18n.language, "neuter", rightCount),
            missing: capitalize(numberToWord(i18n.language, "neuter", missing)),
          })}
        </MessageBox>
      )}
      {!!isPartial && !!selectedIncorrect && (
        <MessageBox variant="warning">
          {t("myNdla.quiz.take.result.partialFeedback", {
            count: rightCount,
            correct: numberToWord(i18n.language, "neuter", rightCount),
            incorrect: numberToWord(i18n.language, "neuter", wrongCount),
            missing: capitalize(numberToWord(i18n.language, "neuter", missing)),
          })}
        </MessageBox>
      )}
    </>
  );
};
