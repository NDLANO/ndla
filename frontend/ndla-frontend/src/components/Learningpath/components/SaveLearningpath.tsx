/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { gql } from "@apollo/client";
import { Button, DialogRoot, DialogTrigger } from "@ndla/primitives";
import { useContext } from "react";
import { useTranslation } from "react-i18next";
import type { GQLSaveLearningpath_LearningpathFragment } from "../../../graphqlTypes";
import { useSaveLearningpathMutation, useUnsaveLearningpathMutation } from "../../../mutations/learningpathMutations";
import { AuthContext } from "../../AuthenticationContext";
import { FavoriteButton } from "../../MyNdla/FavoriteButton";
import { LoginModalContent } from "../../MyNdla/LoginModalContent";
import { useToast } from "../../ToastContext";

interface Props {
  learningpath: GQLSaveLearningpath_LearningpathFragment;
  variant?: "button" | "icon";
}

export const SaveLearningpath = ({ learningpath, variant = "button" }: Props) => {
  const { t } = useTranslation();
  const toast = useToast();
  const { authenticated } = useContext(AuthContext);

  const [saveLearningpath, { loading: saving }] = useSaveLearningpathMutation();
  const [unsaveLearningpath, { loading: unsaving }] = useUnsaveLearningpathMutation();

  if (!authenticated) {
    return (
      <DialogRoot>
        <DialogTrigger asChild>
          {variant === "icon" ? (
            <FavoriteButton isFavorite={false} />
          ) : (
            <Button variant="secondary">{t("learningpathPage.saveLink")}</Button>
          )}
        </DialogTrigger>
        <LoginModalContent title={t("learningpathPage.loginSaveLinkPitch")} />
      </DialogRoot>
    );
  }

  const isSaved = "isSaved" in learningpath && !!learningpath.isSaved;

  const onToggleSaved = async () => {
    const variables = { learningpathId: learningpath.id };
    if (isSaved) {
      const res = await unsaveLearningpath({ variables }).catch(() => undefined);
      toast.create({
        title: res?.data
          ? t("learningpathPage.toast.unsaved", { title: learningpath.title })
          : t("learningpathPage.toast.unsaveFailed"),
      });
    } else {
      const res = await saveLearningpath({ variables }).catch(() => undefined);
      toast.create({
        title: res?.data
          ? t("learningpathPage.toast.saved", { title: learningpath.title })
          : t("learningpathPage.toast.saveFailed"),
      });
    }
  };

  if (variant === "icon") {
    return <FavoriteButton isFavorite={isSaved} onClick={onToggleSaved} disabled={saving || unsaving} />;
  }

  return (
    <Button variant="secondary" onClick={onToggleSaved} loading={saving || unsaving}>
      {isSaved ? t("learningpathPage.unsaveLink") : t("learningpathPage.saveLink")}
    </Button>
  );
};

SaveLearningpath.fragments = {
  learningpath: gql`
    fragment SaveLearningpath_Learningpath on BaseLearningpath {
      id
      title
      ... on Learningpath {
        isSaved
      }
    }
  `,
};
