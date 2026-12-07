/**
 * Copyright (c) 2024-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { useSuspenseQuery } from "@apollo/client/react";
import { styled } from "@ndla/styled-system/jsx";
import { startTransition, Suspense, useMemo } from "react";
import { useTranslation } from "react-i18next";
import { EmptyState } from "../../../../components/MyNdla/EmptyState";
import { SkeletonListIllustration } from "../../../../components/MyNdla/SkeletonListIllustration";
import { PageRainbowSpinner } from "../../../../components/PageSpinner";
import type { GQLMyNdlaLearningpathFragment } from "../../../../graphqlTypes";
import { useStableSearchParams } from "../../../../util/useStableSearchParams";
import { MyNdlaPagination, parsePage } from "../../components/MyNdlaPagination";
import { SettingsMenu } from "../../components/SettingsMenu";
import { SortSelect, type SortOption } from "../../components/SortSelect";
import { myLearningpathQuery } from "../learningpathQueries";
import {
  LEARNINGPATH_SORT_FIRST_ADDED,
  LEARNINGPATH_SORT_LAST_ADDED,
  type LearningpathSort,
  parseLearningpathSort,
} from "../utils";
import { useLearningpathActionHooks } from "./LearningpathActionHooks";
import { LearningpathItem } from "./LearningpathItem";

const LEARNINGPATH_PAGE_SIZE = 10;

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
  const [searchParams, setSearchParams] = useStableSearchParams();
  const page = parsePage(searchParams.get("page"));
  const sort = parseLearningpathSort(searchParams.get("sort"));

  // TODO: Better error handling https://github.com/NDLANO/Issues/issues/4242
  const { data } = useSuspenseQuery(myLearningpathQuery, {
    variables: { page, pageSize: LEARNINGPATH_PAGE_SIZE, sort },
  });

  const learningpaths = data?.myLearningpaths.results ?? [];
  const totalCount = data?.myLearningpaths.totalCount ?? 0;

  if (!totalCount) {
    return (
      <EmptyState
        illustration={<SkeletonListIllustration variant="learningpath" />}
        title={t("myNdla.emptyState.learningpaths.title")}
        description={t("myNdla.emptyState.learningpaths.description")}
      />
    );
  }

  const onPageChange = (newPage: number) =>
    startTransition(() => setSearchParams({ page: newPage.toString() }, { preventScrollReset: true }));
  const onSortChange = (newSort: LearningpathSort) =>
    startTransition(() =>
      setSearchParams(
        { sort: newSort === LEARNINGPATH_SORT_LAST_ADDED ? null : newSort, page: null },
        { preventScrollReset: true },
      ),
    );

  return (
    <>
      <LearningpathSortSelect value={sort} onValueChange={onSortChange} />
      <StyledOl>
        {learningpaths.map((learningpath) => (
          <LearningpathItemWithMenu learningpath={learningpath} key={learningpath.id} />
        ))}
      </StyledOl>
      <MyNdlaPagination
        page={page}
        count={totalCount}
        pageSize={LEARNINGPATH_PAGE_SIZE}
        onPageChange={onPageChange}
        aria-label={t("myNdla.learningpath.pagination")}
      />
    </>
  );
};

interface LearningpathSortSelectProps {
  value: LearningpathSort;
  onValueChange: (value: LearningpathSort) => void;
}

const LearningpathSortSelect = ({ value, onValueChange }: LearningpathSortSelectProps) => {
  const { t } = useTranslation();

  const options: SortOption<LearningpathSort>[] = useMemo(
    () => [
      { value: LEARNINGPATH_SORT_LAST_ADDED, label: t("myNdla.sort.lastAdded") },
      { value: LEARNINGPATH_SORT_FIRST_ADDED, label: t("myNdla.sort.firstAdded") },
    ],
    [t],
  );

  return <SortSelect value={value} options={options} onValueChange={onValueChange} />;
};

interface LearningpathItemWithMenuProps {
  learningpath: GQLMyNdlaLearningpathFragment;
}

const LearningpathItemWithMenu = ({ learningpath }: LearningpathItemWithMenuProps) => {
  const menuItems = useLearningpathActionHooks(learningpath);
  return <LearningpathItem learningpath={learningpath} menu={<SettingsMenu menuItems={menuItems} />} context="list" />;
};
