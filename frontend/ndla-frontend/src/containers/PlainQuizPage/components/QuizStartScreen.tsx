/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { useSuspenseQuery } from "@apollo/client/react";
import { KvissLine, QuestionLine, TimeLine } from "@ndla/icons";
import { Button, DialogRoot, DialogTrigger, Heading, Text } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { Suspense, useContext } from "react";
import { useTranslation } from "react-i18next";
import { AuthContext } from "../../../components/AuthenticationContext";
import { LoginModalContent } from "../../../components/MyNdla/LoginModalContent";
import { useToast } from "../../../components/ToastContext";
import type { GQLQuizFragment, GQLQuizQuery } from "../../../graphqlTypes";
import { useSaveQuizMutation, useUnsaveQuizMutation } from "../../../mutations/quiz/quizMutations";
import { quizIsSavedQuery } from "../../../mutations/quiz/quizQueries";
import { estimateQuizMinutes } from "../../MyNdla/Quiz/utils";
import { CopyQuiz } from "./CopyQuiz";

const Wrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    width: "full",
    maxWidth: "surface.pageMax",
    gap: "medium",
    desktop: {
      gap: "xxlarge",
    },
  },
});

const Content = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "large",
    width: "full",
    desktop: {
      padding: "medium",
    },
  },
});

const Card = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "small",
    width: "full",
    paddingBlock: "medium",
    paddingInline: "small",
    borderRadius: "medium",
    backgroundColor: "surface.brand.3.subtle",
    textAlign: "center",
    boxShadow: "xsmall",
  },
});

const HeroMeta = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "4xsmall",
    width: "full",
  },
});

const AvatarBox = styled("div", {
  base: {
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    flexShrink: "0",
    width: "xxlarge",
    height: "xxlarge",
    color: "text.strong",
    "& > svg": {
      borderRadius: "small",
      backgroundColor: "background.default",
      animation: "var(--animations-quiz-logo-spin)",
      _motionReduce: {
        animation: "[none]",
      },
    },
  },
});

const MetaRow = styled("div", {
  base: {
    display: "flex",
    gap: "xsmall",
    width: "full",
  },
});

const MetaItem = styled("div", {
  base: {
    display: "flex",
    alignItems: "center",
    gap: "xsmall",
    flex: "1",
    minWidth: "0",
    padding: "small",
    backgroundColor: "background.default",
    borderRadius: "medium",
    boxShadow: "xsmall",
  },
});

const MetaText = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "5xsmall",
  },
});

const InfoBox = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xxsmall",
    width: "full",
    padding: "small",
    backgroundColor: "background.default",
    borderRadius: "medium",
    boxShadow: "xsmall",
  },
});

const InfoList = styled("ul", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "3xsmall",
    margin: "0",
    paddingInlineStart: "[21px]",
    listStyleType: "disc",
  },
});

const StartButtonRow = styled("div", {
  base: {
    display: "flex",
    justifyContent: "center",
    width: "full",
  },
});

const StartButton = styled(Button, {
  base: {
    width: "100",
  },
});

const ButtonRow = styled("div", {
  base: {
    display: "flex",
    gap: "xsmall",
    flexWrap: "wrap",
  },
});

interface Props {
  quiz: GQLQuizQuery["quiz"];
  questionCount: number;
  onStart: () => void;
  titleId?: string;
  showActions?: boolean;
}

export const QuizStartScreen = ({ quiz, questionCount, onStart, titleId, showActions }: Props) => {
  const { authenticated, user } = useContext(AuthContext);
  const { t } = useTranslation();
  const estimatedMinutes = estimateQuizMinutes(quiz);

  return (
    <Wrapper>
      <Content>
        <Card>
          <AvatarBox>
            <KvissLine size="large" />
          </AvatarBox>
          <HeroMeta>
            <Heading textStyle="heading.medium" id={titleId}>
              {quiz.title}
            </Heading>
            <Text textStyle="label.small" color="text.subtle">
              {t("myNdla.quiz.take.sharedBy", {
                sharedBy: quiz.owner?.name ?? t("myNdla.quiz.take.sharedByFallback"),
                interpolation: { escapeValue: false },
              })}
            </Text>
          </HeroMeta>
        </Card>
        {!!quiz.description && <Text color="text.subtle">{quiz.description}</Text>}
        <MetaRow>
          <MetaItem>
            <QuestionLine />
            <MetaText>
              <Text textStyle="label.small" color="text.subtle">
                {t("myNdla.quiz.form.tabs.questions")}
              </Text>
              <Text textStyle="label.medium" fontWeight="bold">
                {t("myNdla.quiz.questionCount", { count: questionCount })}
              </Text>
            </MetaText>
          </MetaItem>
          {!!estimatedMinutes && (
            <MetaItem>
              <TimeLine />
              <MetaText>
                <Text textStyle="label.small" color="text.subtle">
                  {t("myNdla.quiz.take.estimatedLabel")}
                </Text>
                <Text textStyle="label.medium" fontWeight="bold">
                  {t("myNdla.quiz.take.estimatedMinutes", {
                    count: estimatedMinutes,
                  })}
                </Text>
              </MetaText>
            </MetaItem>
          )}
        </MetaRow>
        <InfoBox>
          <Text textStyle="label.medium" fontWeight="bold">
            {t("myNdla.quiz.take.beforeStart.title")}
          </Text>
          <InfoList>
            <li>
              <Text textStyle="label.small" color="text.subtle">
                {t("myNdla.quiz.take.beforeStart.selectAnswer")}
              </Text>
            </li>
            <li>
              <Text textStyle="label.small" color="text.subtle">
                {t("myNdla.quiz.take.beforeStart.retry")}
              </Text>
            </li>
          </InfoList>
        </InfoBox>
        <StartButtonRow>
          <StartButton onClick={onStart}>{t("myNdla.quiz.take.start")}</StartButton>
        </StartButtonRow>
      </Content>
      {!!showActions && (
        <ButtonRow>
          {user?.role === "employee" && <CopyQuiz quizId={quiz.id} />}
          {authenticated ? (
            <Suspense
              fallback={
                <Button variant="tertiary" loading>
                  {t("myNdla.quiz.take.saveQuizLink")}
                </Button>
              }
            >
              <SaveQuizButton quiz={quiz} />
            </Suspense>
          ) : (
            <DialogRoot>
              <DialogTrigger asChild>
                <Button variant="tertiary">{t("myNdla.quiz.take.saveQuizLink")}</Button>
              </DialogTrigger>
              <LoginModalContent title={t("myNdla.quiz.take.loginSaveQuizPitch")} />
            </DialogRoot>
          )}
        </ButtonRow>
      )}
    </Wrapper>
  );
};

interface SaveQuizButtonProps {
  quiz: GQLQuizFragment;
}

const SaveQuizButton = ({ quiz }: SaveQuizButtonProps) => {
  const { t } = useTranslation();
  const toast = useToast();
  const { data } = useSuspenseQuery(quizIsSavedQuery, { variables: { id: quiz.id } });
  const [saveQuiz, { loading: saving }] = useSaveQuizMutation();
  const [unsaveQuiz, { loading: unsaving }] = useUnsaveQuizMutation();

  const isSaved = !!data?.quiz.isSaved;

  const onToggleSaved = async () => {
    if (isSaved) {
      const res = await unsaveQuiz({ variables: { quizId: quiz.id } }).catch(() => undefined);
      toast.create({
        title: res?.data?.unsaveQuiz
          ? t("myNdla.quiz.toast.unsaved", { title: quiz.title })
          : t("myNdla.quiz.toast.unsaveFailed"),
      });
    } else {
      const res = await saveQuiz({ variables: { quizId: quiz.id } }).catch(() => undefined);
      toast.create({
        title: res?.data?.saveQuiz
          ? t("myNdla.quiz.toast.savedShared", { title: quiz.title })
          : t("myNdla.quiz.toast.savedSharedFailed"),
      });
    }
  };

  return (
    <Button variant="tertiary" onClick={onToggleSaved} loading={saving || unsaving}>
      {isSaved ? t("myNdla.quiz.take.unsaveQuizLink") : t("myNdla.quiz.take.saveQuizLink")}
    </Button>
  );
};
