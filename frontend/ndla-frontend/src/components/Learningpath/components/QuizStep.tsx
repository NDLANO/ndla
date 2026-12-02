/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { gql } from "@apollo/client";
import { useSuspenseQuery } from "@apollo/client/react";
import { Suspense } from "react";
import { QuizFlow } from "../../../containers/PlainQuizPage/components/QuizFlow";
import { quizQuery } from "../../../mutations/quiz/quizQueries";
import { ContentPlaceholder } from "../../ContentPlaceholder";
import { InactiveMessageBox } from "../../InactiveMessageBox";
import { ResourceContent } from "../../Resource/ResourceLayout";

interface Props {
  quizId: string;
  skipToContentId?: string;
  isInactive?: boolean;
}

export const QuizStep = (props: Props) => (
  <Suspense
    fallback={
      <ResourceContent variant="content">
        <ContentPlaceholder variant="content" />
      </ResourceContent>
    }
  >
    <QuizStepContent {...props} />
  </Suspense>
);

const QuizStepContent = ({ quizId, skipToContentId, isInactive }: Props) => {
  const { data } = useSuspenseQuery(quizQuery, { variables: { id: quizId } });

  if (!data?.quiz) {
    return null;
  }

  return (
    <ResourceContent variant="content">
      {!!isInactive && <InactiveMessageBox />}
      <QuizFlow key={data.quiz.id} quiz={data.quiz} titleId={skipToContentId} />
    </ResourceContent>
  );
};

QuizStep.fragments = {
  learningpathStep: gql`
    fragment QuizStep_LearningpathStep on BaseLearningpathStep {
      id
      quizId
    }
  `,
};
