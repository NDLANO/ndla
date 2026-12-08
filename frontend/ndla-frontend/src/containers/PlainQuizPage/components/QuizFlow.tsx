/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Text } from "@ndla/primitives";
import { useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { useToast } from "../../../components/ToastContext";
import type { GQLCheckQuizMutation, GQLQuizQuery } from "../../../graphqlTypes";
import { useCheckQuizMutation } from "../../../mutations/quiz/quizMutations";
import { buildQuizSession } from "../../MyNdla/Quiz/utils";
import { QuizQuestionScreen } from "./QuizQuestionScreen";
import { QuizResultScreen } from "./QuizResultScreen";
import { QuizStartScreen } from "./QuizStartScreen";

interface Props {
  quiz: GQLQuizQuery["quiz"];
  titleId?: string;
  showActions?: boolean;
}

export const QuizFlow = ({ quiz, titleId, showActions }: Props) => {
  const { t } = useTranslation();
  const toast = useToast();
  const session = useMemo(() => buildQuizSession(quiz), [quiz]);
  const [started, setStarted] = useState(false);
  const [questionIndex, setQuestionIndex] = useState(0);
  const [previousQuestionNumber, setPreviousQuestionNumber] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string[]>>({});
  const [result, setResult] = useState<GQLCheckQuizMutation["checkQuiz"] | null>(null);
  const [checkQuiz, { loading: checking }] = useCheckQuizMutation();

  const onStart = () => {
    setQuestionIndex(0);
    setPreviousQuestionNumber(0);
    setResult(null);
    setStarted(true);
  };

  const currentQuestionId = session[questionIndex]?.id;

  const saveCurrentAnswer = (answerIds: string[]) => {
    if (currentQuestionId) {
      setAnswers((prev) => ({ ...prev, [currentQuestionId]: answerIds }));
    }
  };

  const onFinish = async (answerIds: string[]) => {
    saveCurrentAnswer(answerIds);
    const finalAnswers = { ...answers, [currentQuestionId!]: answerIds };
    const { data: checkData, error } = await checkQuiz({
      variables: {
        quizId: quiz.id,
        answers: session.map((question) => ({
          questionId: question.id,
          selectedAlternativeIds: finalAnswers[question.id] ?? [],
        })),
      },
    });
    if (error || !checkData) {
      toast.create({ title: t("myNdla.quiz.take.checkQuizFailed") });
      return;
    }
    setResult(checkData.checkQuiz);
  };

  const onNextQuestion = (answerIds: string[]) => {
    if (questionIndex === session.length - 1) {
      onFinish(answerIds);
      return;
    }
    saveCurrentAnswer(answerIds);
    setPreviousQuestionNumber(questionIndex + 1);
    setQuestionIndex((prev) => Math.min(prev + 1, session.length - 1));
  };

  const onPreviousQuestion = (answerIds: string[]) => {
    saveCurrentAnswer(answerIds);
    if (questionIndex === 0) {
      setStarted(false);
      return;
    }
    setPreviousQuestionNumber(questionIndex + 1);
    setQuestionIndex((prev) => Math.max(prev - 1, 0));
  };

  const onRetry = () => {
    setAnswers({});
    setResult(null);
    setQuestionIndex(0);
    setPreviousQuestionNumber(0);
    setStarted(false);
  };

  if (!session.length) {
    return (
      <Text textStyle="label.medium" fontWeight="light">
        {t("myNdla.quiz.take.noQuestions")}
      </Text>
    );
  }

  if (!started) {
    return (
      <QuizStartScreen
        quiz={quiz}
        questionCount={session.length}
        onStart={onStart}
        titleId={titleId}
        showActions={showActions}
      />
    );
  }

  if (result) {
    return (
      <QuizResultScreen
        quizTitle={quiz.title}
        session={session}
        answers={answers}
        result={result}
        randomOrder={quiz.displaySettings.randomOrder}
        wantsSubset={quiz.displaySettings.randomSubset}
        onRetry={onRetry}
      />
    );
  }

  return (
    <QuizQuestionScreen
      key={questionIndex}
      quizTitle={quiz.title}
      titleId={titleId}
      question={session[questionIndex]!}
      questionNumber={questionIndex + 1}
      previousQuestionNumber={previousQuestionNumber}
      questionCount={session.length}
      initialAnswerIds={answers[session[questionIndex]!.id]}
      onBack={onPreviousQuestion}
      onNext={onNextQuestion}
      isLast={questionIndex === session.length - 1}
      finishing={checking}
    />
  );
};
