/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { skipToken, useSuspenseQuery } from "@apollo/client/react";
import { NdlaLogoText, Text } from "@ndla/primitives";
import { SafeLink } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import { Suspense } from "react";
import { useTranslation } from "react-i18next";
import { useParams } from "react-router";
import { DefaultErrorMessagePage } from "../components/DefaultErrorMessage";
import { PageContainer, PageLayout } from "../components/Layout/PageContainer";
import { PageRainbowSpinner } from "../components/PageSpinner";
import { PageTitle } from "../components/PageTitle";
import { RestrictedContent } from "../components/RestrictedBlock";
import { RobotsMeta } from "../components/RobotsMeta";
import { ToastProvider } from "../components/ToastContext";
import { SKIP_TO_CONTENT_ID } from "../constants";
import { FavoritesHeart } from "../containers/MyNdla/components/FavoritesHeart";
import { sharedQuizLink } from "../containers/MyNdla/Quiz/utils";
import { NotFoundPage } from "../containers/NotFoundPage/NotFoundPage";
import { QuizFlow } from "../containers/PlainQuizPage/components/QuizFlow";
import { quizQuery } from "../mutations/quiz/quizQueries";
import { NDLAError } from "../util/error/NDLAError";
import { isUuid } from "../util/urlHelper";
import { PostResizeMessage } from "./PostResizeMessage";

const StyledLayout = styled(PageLayout, {
  base: {
    minHeight: "[100vh]",
    backgroundColor: "background.strong",
  },
});

const Content = styled("div", {
  base: {
    position: "relative",
    display: "flex",
    flexDirection: "column",
    gap: "4xlarge",
    paddingBlockStart: "medium",
    paddingBlockEnd: "xxlarge",
    tablet: {
      paddingInline: "small",
    },
    desktop: {
      paddingBlockStart: "5xlarge",
      paddingBlockEnd: "4xlarge",
    },
  },
});

const Footer = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "small",
    textAlign: "center",
  },
});

const StyledText = styled(Text, {
  base: {
    "& a": {
      color: "[inherit]",
    },
  },
});

export const QuizIframePage = () => {
  const { quizId } = useParams();

  if (!isUuid(quizId)) return <NotFoundPage />;

  return (
    <ToastProvider>
      <Suspense fallback={<PageRainbowSpinner />}>
        <QuizIframePageContent />
      </Suspense>
    </ToastProvider>
  );
};

const QuizIframePageContent = () => {
  const { t, i18n } = useTranslation();
  const { quizId } = useParams();
  const { data, error } = useSuspenseQuery(quizQuery, !quizId ? skipToken : { variables: { id: quizId } });

  const quiz = data?.quiz;

  if (error || !quiz) {
    return (
      <DefaultErrorMessagePage error={error ?? new NDLAError("Missing quiz in quiz response for QuizIframePage")} />
    );
  }

  return (
    <StyledLayout>
      <PageTitle title={quiz.title} useLocationForCustomPath={true} />
      <RobotsMeta />
      <PostResizeMessage selector="[data-quiz-embed]" />
      <FavoritesHeart position="top" desktopOnly />
      <Content data-quiz-embed="">
        <PageContainer variant="content" padding="none" asChild consumeCss>
          <main>
            <RestrictedContent>
              <QuizFlow key={quiz.id} quiz={quiz} titleId={SKIP_TO_CONTENT_ID} />
            </RestrictedContent>
          </main>
        </PageContainer>
        <Footer>
          <NdlaLogoText />
          <StyledText color="text.subtle">
            <SafeLink to={sharedQuizLink(quiz.id, i18n.language)} target="_blank">
              {`${t("createdBy.content")} ${t("createdBy.text")} ndla.no`}
            </SafeLink>
          </StyledText>
        </Footer>
      </Content>
    </StyledLayout>
  );
};

export default QuizIframePage;
