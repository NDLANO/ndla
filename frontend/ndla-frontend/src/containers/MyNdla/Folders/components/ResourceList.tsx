/**
 * Copyright (c) 2022-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { useSuspenseQuery } from "@apollo/client/react";
import { CloseLine } from "@ndla/icons";
import { Button, CheckboxGroup, DialogContent, DialogRoot, DialogTrigger } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { keyBy } from "@ndla/util";
import { Suspense, useCallback, useContext, useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { AuthContext } from "../../../../components/AuthenticationContext";
import { BlockWrapper } from "../../../../components/MyNdla/BlockWrapper";
import { EmptyState } from "../../../../components/MyNdla/EmptyState";
import { HeartArticleIllustration } from "../../../../components/MyNdla/HeartIllustrations";
import type {
  GQLFolderFragment,
  GQLMyNdlaResourceFragment,
  GQLMyNdlaResourceMetaFragment,
} from "../../../../graphqlTypes";
import { myNdlaResourceMetaSearchQuery } from "../../../../mutations/folder/folderQueries";
import { useStableSearchParams } from "../../../../util/useStableSearchParams";
import { MyNdlaPagination, parsePage } from "../../components/MyNdlaPagination";
import { keyId, sortAndFilterResources } from "../util";
import { CopyResourcesDialogContent, MoveResourcesDialogContent } from "./BatchProcessResources";
import { CreateLearningpathFromResourcesDialogContent } from "./CreateLearningpathFromResourcesDialogContent";
import { DeleteResourcesDialogContent } from "./DeleteResourcesDialogContent";
import { ResourceSortOption } from "./ResourceSortOption";
import { ResourceWithMenu } from "./ResourceWithMenu";
import { TagsFilter } from "./TagsFilter";

const ListContainer = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "medium",
  },
});

const ListOptionsWrapper = styled("div", {
  base: {
    display: "flex",
    gap: "xsmall",
    alignItems: "flex-end",
    marginLeft: "auto",
  },
});

const ListActionsWrapper = styled("div", {
  base: {
    display: "flex",
    flexWrap: "wrap",
    gap: "medium",
  },
});

const BatchSelectOptionsWrapper = styled("div", {
  base: {
    display: "flex",
    padding: "xsmall",
    gap: "xsmall",
    alignItems: "center",
    background: "surface.default",
    boxShadow: "xsmall",
    transitionDuration: "fast",
    transitionProperty: "[opacity]",
    transitionTimingFunction: "[ease-in-out]",
    opacity: "0",
  },
  variants: {
    visible: {
      true: {
        opacity: "1",
      },
      false: {},
    },
  },
});

const StyledButton = styled(Button, {
  base: {
    whiteSpace: "nowrap",
  },
});

const RESOURCE_PAGE_SIZE = 10;

interface Props {
  selectedFolder: GQLFolderFragment | undefined;
  resources: GQLMyNdlaResourceFragment[];
  labelledBy: string;
}

export const ResourceList = (props: Props) => (
  <Suspense fallback={<ResourceListView {...props} keyedData={{}} loading />}>
    <ResourceListWithMeta {...props} />
  </Suspense>
);

const ResourceListWithMeta = (props: Props) => {
  const searchQuery = useSuspenseQuery(myNdlaResourceMetaSearchQuery, {
    variables: {
      resources: props.resources.map((r) => ({
        id: r.resourceId,
        path: r.path,
        resourceType: r.resourceType,
      })),
    },
  });

  const keyedData = keyBy(searchQuery.data?.myNdlaResourceMetaSearch ?? [], (resource) =>
    keyId(resource.type, resource.id),
  );

  return <ResourceListView {...props} keyedData={keyedData} loading={false} />;
};

interface ViewProps extends Props {
  keyedData: Record<string, GQLMyNdlaResourceMetaFragment | undefined>;
  loading: boolean;
}

const ResourceListView = ({ selectedFolder, resources, labelledBy, keyedData, loading }: ViewProps) => {
  const { t } = useTranslation();
  const [params, setParams] = useStableSearchParams();
  const [selectedResourceIds, setSelectedResourceIds] = useState<string[]>([]);
  const [isBatchSelecting, setIsBatchSelecting] = useState(false);
  const { user } = useContext(AuthContext);

  const onSuccessfulMutation = useCallback(() => {
    setSelectedResourceIds([]);
    setIsBatchSelecting(false);
  }, []);

  const keyedResources = keyBy(resources, (resource) => resource.id);

  const selectedResources = useMemo(() => {
    return selectedResourceIds.reduce<GQLMyNdlaResourceFragment[]>((acc, curr) => {
      const found = keyedResources[curr];
      if (found) {
        acc.push(found);
      }
      return acc;
    }, []);
  }, [keyedResources, selectedResourceIds]);

  const hasSelectedResources = selectedResources.length > 0;

  const sortedAndFilteredResources = useMemo(() => {
    return sortAndFilterResources(params, keyedData, resources);
  }, [params, keyedData, resources]);

  if (!resources.length) {
    return (
      <EmptyState
        illustration={<HeartArticleIllustration />}
        title={t("myNdla.emptyState.resources.title")}
        description={t("myNdla.emptyState.resources.description")}
      />
    );
  }

  const pageCount = Math.ceil(sortedAndFilteredResources.length / RESOURCE_PAGE_SIZE);
  const page = Math.min(parsePage(params.get("page")), pageCount);
  const pageResources = sortedAndFilteredResources.slice((page - 1) * RESOURCE_PAGE_SIZE, page * RESOURCE_PAGE_SIZE);

  return (
    <ListContainer>
      <ListActionsWrapper>
        <TagsFilter resources={resources} />
        <ListOptionsWrapper>
          <StyledButton
            variant="secondary"
            size="small"
            onClick={() => {
              if (isBatchSelecting) {
                setSelectedResourceIds([]);
              }
              setIsBatchSelecting((p) => !p);
            }}
            data-state={isBatchSelecting ? "on" : undefined}
          >
            {t("myNdla.resource.batchSelect")}
            {!!isBatchSelecting && <CloseLine />}
          </StyledButton>
          <ResourceSortOption />
        </ListOptionsWrapper>
      </ListActionsWrapper>
      {!!isBatchSelecting && (
        <BatchSelectOptionsWrapper visible>
          <DialogRoot>
            <DialogTrigger asChild>
              <Button variant="secondary" disabled={!hasSelectedResources}>
                {t("myNdla.resource.move")}
              </Button>
            </DialogTrigger>
            <DialogContent>
              <MoveResourcesDialogContent
                currentFolder={selectedFolder}
                resources={selectedResources}
                onSuccessfulMutation={onSuccessfulMutation}
              />
            </DialogContent>
          </DialogRoot>
          <DialogRoot>
            <DialogTrigger asChild>
              <Button variant="secondary" disabled={!hasSelectedResources}>
                {t("myNdla.resource.copy")}
              </Button>
            </DialogTrigger>
            <DialogContent>
              <CopyResourcesDialogContent
                currentFolder={selectedFolder}
                resources={selectedResources}
                onSuccessfulMutation={onSuccessfulMutation}
              />
            </DialogContent>
          </DialogRoot>
          <DialogRoot>
            <DialogTrigger asChild>
              <Button variant="secondary" disabled={!hasSelectedResources}>
                {t("myNdla.resource.remove")}
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DeleteResourcesDialogContent
                selectedFolder={selectedFolder}
                resourceIds={selectedResourceIds}
                onSuccessfulMutation={onSuccessfulMutation}
              />
            </DialogContent>
          </DialogRoot>
          {user?.role === "employee" && (
            <DialogRoot>
              <DialogTrigger asChild>
                <Button variant="secondary" disabled={!hasSelectedResources}>
                  {t("myNdla.resource.createLearningpath")}
                </Button>
              </DialogTrigger>
              <DialogContent>
                <CreateLearningpathFromResourcesDialogContent
                  resources={selectedResources}
                  keyedData={keyedData}
                  onSuccessfulMutation={onSuccessfulMutation}
                />
              </DialogContent>
            </DialogRoot>
          )}
        </BatchSelectOptionsWrapper>
      )}
      <CheckboxGroup value={selectedResourceIds} onValueChange={setSelectedResourceIds}>
        <BlockWrapper aria-labelledby={labelledBy}>
          {pageResources.map((resource) => (
            <ResourceWithMenu
              resource={resource}
              key={resource.id}
              loading={loading}
              resourceMeta={keyedData[keyId(resource.resourceType, resource.resourceId)]}
              selectedFolder={selectedFolder}
              isBatchSelecting={isBatchSelecting}
              isSelected={selectedResourceIds.includes(resource.id)}
            />
          ))}
        </BlockWrapper>
      </CheckboxGroup>
      <MyNdlaPagination
        page={page}
        count={sortedAndFilteredResources.length}
        pageSize={RESOURCE_PAGE_SIZE}
        onPageChange={(newPage) => setParams({ page: newPage.toString() }, { preventScrollReset: true })}
        aria-label={t("myNdla.folder.resourcesPagination")}
      />
    </ListContainer>
  );
};
