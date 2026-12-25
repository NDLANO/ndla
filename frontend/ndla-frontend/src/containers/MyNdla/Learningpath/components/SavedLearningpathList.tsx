/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { gql, type TypedDocumentNode } from "@apollo/client";
import { useSuspenseQuery } from "@apollo/client/react";
import { ArrowRightLine, DeleteBinLine } from "@ndla/icons";
import { styled } from "@ndla/styled-system/jsx";
import { startTransition, useMemo } from "react";
import { useTranslation } from "react-i18next";
import { EmptyState } from "../../../../components/MyNdla/EmptyState";
import { SkeletonListIllustration } from "../../../../components/MyNdla/SkeletonListIllustration";
import { useToast } from "../../../../components/ToastContext";
import type {
  GQLSavedLearningpathFragment,
  GQLSavedLearningpathsQuery,
  GQLSavedLearningpathsQueryVariables,
} from "../../../../graphqlTypes";
import { useUnsaveLearningpathMutation } from "../../../../mutations/learningpathMutations";
import { routes } from "../../../../routeHelpers";
import { useStableSearchParams } from "../../../../util/useStableSearchParams";
import { MyNdlaPagination, parsePage } from "../../components/MyNdlaPagination";
import { type MenuItemProps, SettingsMenu } from "../../components/SettingsMenu";
import { LearningpathItem } from "./LearningpathItem";

const SAVED_LEARNINGPATH_PAGE_SIZE = 10;
export const SAVED_LEARNINGPATHS_HEADING_ID = "saved-learningpaths-heading";

const savedLearningpathFragment = gql`
  fragment SavedLearningpath on Learningpath {
    id
    title
    created
    copyright {
      contributors {
        type
        name
      }
    }
  }
`;

const savedLearningpathsQuery: TypedDocumentNode<GQLSavedLearningpathsQuery, GQLSavedLearningpathsQueryVariables> = gql`
  query savedLearningpaths($page: Int, $pageSize: Int) {
    savedLearningpaths(page: $page, pageSize: $pageSize) {
      totalCount
      page
      pageSize
      results {
        ...SavedLearningpath
      }
    }
  }
  ${savedLearningpathFragment}
`;

const StyledOl = styled("ol", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xxsmall",
    width: "full",
    listStyle: "none",
  },
});

export const SavedLearningpathList = () => {
  const { t } = useTranslation();
  const [searchParams, setSearchParams] = useStableSearchParams();
  const page = parsePage(searchParams.get("savedPage"));

  // The backend always returns saved learning paths with the most recently saved first, so there is no sort option.
  const { data } = useSuspenseQuery(savedLearningpathsQuery, {
    variables: { page, pageSize: SAVED_LEARNINGPATH_PAGE_SIZE },
  });

  const learningpaths = data?.savedLearningpaths.results ?? [];
  const totalCount = data?.savedLearningpaths.totalCount ?? 0;

  if (!totalCount) {
    return (
      <EmptyState
        illustration={<SkeletonListIllustration variant="learningpath" />}
        title={t("myNdla.emptyState.savedLearningpaths.title")}
        description={t("myNdla.emptyState.savedLearningpaths.description")}
      />
    );
  }

  const onPageChange = (newPage: number) =>
    startTransition(() => setSearchParams({ savedPage: newPage.toString() }, { preventScrollReset: true }));

  return (
    <>
      <StyledOl aria-labelledby={SAVED_LEARNINGPATHS_HEADING_ID}>
        {learningpaths.map((learningpath) => (
          <SavedLearningpathListItem learningpath={learningpath} key={learningpath.id} />
        ))}
      </StyledOl>
      <MyNdlaPagination
        page={page}
        count={totalCount}
        pageSize={SAVED_LEARNINGPATH_PAGE_SIZE}
        onPageChange={onPageChange}
        aria-label={t("myNdla.learningpath.savedLearningpaths.pagination")}
      />
    </>
  );
};

interface SavedLearningpathListItemProps {
  learningpath: GQLSavedLearningpathFragment;
}

const SavedLearningpathListItem = ({ learningpath }: SavedLearningpathListItemProps) => {
  const { t } = useTranslation();
  const toast = useToast();
  const [unsaveLearningpath] = useUnsaveLearningpathMutation();

  const menuItems: MenuItemProps[] = useMemo(
    () => [
      {
        type: "link",
        text: t("myNdla.learningpath.menu.goToLearningpath"),
        link: routes.learningpath(learningpath.id),
        value: "goToLearningpath",
        icon: <ArrowRightLine />,
      },
      {
        type: "action",
        text: t("myNdla.learningpath.menu.unsave"),
        value: "unsaveLearningpath",
        variant: "destructive",
        icon: <DeleteBinLine />,
        onClick: async () => {
          const res = await unsaveLearningpath({ variables: { learningpathId: learningpath.id } }).catch(
            () => undefined,
          );
          toast.create({
            title: res?.data
              ? t("learningpathPage.toast.unsaved", { title: learningpath.title })
              : t("learningpathPage.toast.unsaveFailed"),
          });
        },
      },
    ],
    [learningpath.id, learningpath.title, t, toast, unsaveLearningpath],
  );

  const author =
    learningpath.copyright.contributors[0]?.name ?? t("myNdla.learningpath.savedLearningpaths.authorFallback");

  return (
    <LearningpathItem
      learningpath={learningpath}
      menu={<SettingsMenu menuItems={menuItems} />}
      context="list"
      to={routes.learningpath(learningpath.id)}
      author={author}
    />
  );
};
