/**
 * Copyright (c) 2024-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { useSuspenseQuery } from "@apollo/client/react";
import { styled } from "@ndla/styled-system/jsx";
import { Suspense } from "react";
import { useTranslation } from "react-i18next";
import { EmptyState } from "../../../../components/MyNdla/EmptyState";
import { SkeletonListIllustration } from "../../../../components/MyNdla/SkeletonListIllustration";
import { PageRainbowSpinner } from "../../../../components/PageSpinner";
import type { GQLMyNdlaLearningpathFragment } from "../../../../graphqlTypes";
import { SettingsMenu } from "../../components/SettingsMenu";
import { myLearningpathQuery } from "../learningpathQueries";
import { useLearningpathActionHooks } from "./LearningpathActionHooks";
import { LearningpathItem } from "./LearningpathItem";

const StyledOl = styled("ol", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xxsmall",
    width: "full",
    listStyle: "none",
  },
});

export const LearningpathList = () => (
  <Suspense fallback={<PageRainbowSpinner />}>
    <LearningpathListContent />
  </Suspense>
);

const LearningpathListContent = () => {
  const { t } = useTranslation();

  // TODO: Better error handling https://github.com/NDLANO/Issues/issues/4242
  const { data } = useSuspenseQuery(myLearningpathQuery);

  if (!data?.myLearningpaths?.length) {
    return (
      <EmptyState
        illustration={<SkeletonListIllustration variant="learningpath" />}
        title={t("myNdla.emptyState.learningpaths.title")}
        description={t("myNdla.emptyState.learningpaths.description")}
      />
    );
  }

  return (
    <StyledOl>
      {data.myLearningpaths.map((learningpath) => (
        <LearningpathItemWithMenu learningpath={learningpath} key={learningpath.id} />
      ))}
    </StyledOl>
  );
};

interface LearningpathItemWithMenuProps {
  learningpath: GQLMyNdlaLearningpathFragment;
}

const LearningpathItemWithMenu = ({ learningpath }: LearningpathItemWithMenuProps) => {
  const menuItems = useLearningpathActionHooks(learningpath);
  return <LearningpathItem learningpath={learningpath} menu={<SettingsMenu menuItems={menuItems} />} context="list" />;
};
