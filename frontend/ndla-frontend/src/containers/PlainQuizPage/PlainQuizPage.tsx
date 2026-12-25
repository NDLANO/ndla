/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { skipToken, useSuspenseQuery } from "@apollo/client/react";
import { styled } from "@ndla/styled-system/jsx";
import { Suspense } from "react";
import { useTranslation } from "react-i18next";
import { useParams } from "react-router";
import { DefaultErrorMessagePage } from "../../components/DefaultErrorMessage";
import { PageContainer, PageLayout } from "../../components/Layout/PageContainer";
import { PageRainbowSpinner } from "../../components/PageSpinner";
import { PageTitle } from "../../components/PageTitle";
import { RestrictedContent } from "../../components/RestrictedBlock";
import { SocialMediaMetadata } from "../../components/SocialMediaMetadata";
import config from "../../config";
import { SKIP_TO_CONTENT_ID } from "../../constants";
import { quizQuery } from "../../mutations/quiz/quizQueries";
import { NDLAError } from "../../util/error/NDLAError";
import { isUuid } from "../../util/urlHelper";
import { FavoritesHeart } from "../MyNdla/components/FavoritesHeart";
import { sharedQuizLink } from "../MyNdla/Quiz/utils";
import { NotFoundPage } from "../NotFoundPage/NotFoundPage";
import { QuizFlow } from "./components/QuizFlow";

const StyledLayout = styled(PageLayout, {
  base: {
    backgroundColor: "background.strong",
  },
});

export const PlainQuizPage = () => {
  const { quizId } = useParams();

  if (!isUuid(quizId)) return <NotFoundPage />;

  return (
    <Suspense fallback={<PageRainbowSpinner />}>
      <PlainQuizPageContent />
    </Suspense>
  );
};

const PlainQuizPageContent = () => {
  const { t, i18n } = useTranslation();
  const { quizId } = useParams();
  const { data, error } = useSuspenseQuery(quizQuery, !quizId ? skipToken : { variables: { id: quizId } });

  const quiz = data?.quiz;

  if (error || !quiz) {
    return (
      <DefaultErrorMessagePage error={error ?? new NDLAError("Missing quiz in quiz response for PlainQuizPage")} />
    );
  }

  const sharedBy = t("myNdla.quiz.take.sharedBy", {
    sharedBy: quiz.owner?.name ?? t("myNdla.quiz.take.sharedByFallback"),
    interpolation: { escapeValue: false },
  });
  const oembedUrl = `${config.ndlaFrontendDomain}/oembed?url=${sharedQuizLink(quiz.id, i18n.language)}`;

  return (
    <StyledLayout>
      <FavoritesHeart position="top" desktopOnly />
      <PageContainer
        variant="content"
        padding="none"
        asChild
        consumeCss
        css={{
          position: "relative",
          zIndex: "[1]",
          mobile: { paddingBlockStart: "medium", paddingBlockEnd: "4xlarge" },
          tablet: { paddingBlockStart: "medium", paddingInline: "small", paddingBlockEnd: "3xlarge" },
          desktop: { padding: "[32px]", paddingBlock: "5xlarge" },
        }}
      >
        <main>
          <PageTitle title={quiz.title} useLocationForCustomPath={true} />
          <SocialMediaMetadata
            type="website"
            title={quiz.title}
            description={quiz.description ? `${sharedBy}. ${quiz.description}` : sharedBy}
            useLocationForCanonicalPath={true}
          >
            <meta name="robots" content="noindex, nofollow" />
            <link rel="alternate" type="application/json+oembed" href={oembedUrl} title={quiz.title} />
          </SocialMediaMetadata>
          <RestrictedContent>
            <QuizFlow key={quiz.id} quiz={quiz} titleId={SKIP_TO_CONTENT_ID} showActions />
          </RestrictedContent>
        </main>
      </PageContainer>
    </StyledLayout>
  );
};

export default PlainQuizPage;
