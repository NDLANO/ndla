/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { gql, type TypedDocumentNode } from "@apollo/client";
import { useMutation } from "@apollo/client/react";
import { Button, DialogRoot, DialogTrigger } from "@ndla/primitives";
import { useContext } from "react";
import { useTranslation } from "react-i18next";
import type {
  GQLSaveLearningpath_LearningpathFragment,
  GQLSaveLearningpathMutation,
  GQLSaveLearningpathMutationVariables,
  GQLUnsaveLearningpathMutation,
  GQLUnsaveLearningpathMutationVariables,
} from "../../../graphqlTypes";
import { AuthContext } from "../../AuthenticationContext";
import { FavoriteButton } from "../../MyNdla/FavoriteButton";
import { LoginModalContent } from "../../MyNdla/LoginModalContent";
import { useToast } from "../../ToastContext";

interface Props {
  learningpath: GQLSaveLearningpath_LearningpathFragment;
  variant?: "button" | "icon";
}

const saveLearningpathMutation: TypedDocumentNode<GQLSaveLearningpathMutation, GQLSaveLearningpathMutationVariables> =
  gql`
    mutation saveLearningpath($learningpathId: Int!) {
      saveLearningpath(learningpathId: $learningpathId)
    }
  `;

const unsaveLearningpathMutation: TypedDocumentNode<
  GQLUnsaveLearningpathMutation,
  GQLUnsaveLearningpathMutationVariables
> = gql`
  mutation unsaveLearningpath($learningpathId: Int!) {
    unsaveLearningpath(learningpathId: $learningpathId)
  }
`;

export const SaveLearningpath = ({ learningpath, variant = "button" }: Props) => {
  const { t } = useTranslation();
  const toast = useToast();
  const { authenticated } = useContext(AuthContext);

  const [saveLearningpath, { loading: saving }] = useMutation(saveLearningpathMutation, {
    update: (cache, _result, { variables }) => {
      cache.modify({
        id: cache.identify({ __typename: "Learningpath", id: variables?.learningpathId }),
        fields: { isSaved: () => true },
      });
      cache.evict({ fieldName: "savedLearningpaths" });
    },
  });
  const [unsaveLearningpath, { loading: unsaving }] = useMutation(unsaveLearningpathMutation, {
    update: (cache, _result, { variables }) => {
      cache.modify({
        id: cache.identify({ __typename: "Learningpath", id: variables?.learningpathId }),
        fields: { isSaved: () => false },
      });
      cache.evict({ fieldName: "savedLearningpaths" });
    },
  });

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
