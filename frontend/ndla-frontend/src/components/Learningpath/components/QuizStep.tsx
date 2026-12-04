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
import { NOT_FOUND } from "../../../statusCodes";
import { hasAccessDeniedStatus, hasNotFoundStatus } from "../../../util/handleError";
import { ContentPlaceholder } from "../../ContentPlaceholder";
import { ErrorNotice } from "../../ErrorNotice";
import { InactiveMessageBox } from "../../InactiveMessageBox";
import { ResourceContent } from "../../Resource/ResourceLayout";
import { RestrictedContent } from "../../RestrictedBlock";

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
  const { data, error } = useSuspenseQuery(quizQuery, { variables: { id: quizId } });

  if (!data?.quiz) {
    return hasNotFoundStatus(error) || hasAccessDeniedStatus(error) ? (
      <ErrorNotice statusCode={NOT_FOUND} applySkipToContentId={!!skipToContentId} />
    ) : null;
  }

  return (
    <ResourceContent variant="content">
      {!!isInactive && <InactiveMessageBox />}
      <RestrictedContent>
        <QuizFlow key={data.quiz.id} quiz={data.quiz} titleId={skipToContentId} />
      </RestrictedContent>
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
