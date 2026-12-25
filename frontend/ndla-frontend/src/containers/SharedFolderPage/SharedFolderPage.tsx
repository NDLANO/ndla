/**
 * Copyright (c) 2024-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { skipToken, useSuspenseQuery } from "@apollo/client/react";
import { FolderUserLine, InformationLine } from "@ndla/icons";
import { Button, Heading, MessageBox, Text } from "@ndla/primitives";
import { SafeLinkButton } from "@ndla/safelink";
import { HStack, styled } from "@ndla/styled-system/jsx";
import { keyBy } from "@ndla/util";
import { Suspense, useContext, useId } from "react";
import { useTranslation } from "react-i18next";
import { useParams } from "react-router";
import { AuthContext } from "../../components/AuthenticationContext";
import { DefaultErrorMessagePage } from "../../components/DefaultErrorMessage";
import { PageContainer, PageLayout } from "../../components/Layout/PageContainer";
import { BlockWrapper } from "../../components/MyNdla/BlockWrapper";
import { CopyFolderModal } from "../../components/MyNdla/CopyFolderModal";
import { Folder } from "../../components/MyNdla/Folder";
import { ListResource } from "../../components/MyNdla/ListResource";
import { MyNdlaTitle } from "../../components/MyNdla/MyNdlaTitle";
import { PageRainbowSpinner } from "../../components/PageSpinner";
import { PageTitle } from "../../components/PageTitle";
import { RobotsMeta } from "../../components/RobotsMeta";
import { SocialMediaMetadata } from "../../components/SocialMediaMetadata";
import type { GQLFolderFragment, GQLMyNdlaResourceFragment, GQLSharedFolderFragment } from "../../graphqlTypes";
import { myNdlaResourceMetaSearchQuery, sharedFolderQueryDef } from "../../mutations/folder/folderQueries";
import { routes } from "../../routeHelpers";
import { NDLAError } from "../../util/error/NDLAError";
import { isUuid } from "../../util/urlHelper";
import { useStableSearchParams } from "../../util/useStableSearchParams";
import { FavoritesHeart } from "../MyNdla/components/FavoritesHeart";
import { ResourceSortOption } from "../MyNdla/Folders/components/ResourceSortOption";
import { keyId, sortAndFilterResources } from "../MyNdla/Folders/util";
import { NotFoundPage } from "../NotFoundPage/NotFoundPage";
import { SaveLink } from "./components/SaveLink";

const StyledLayout = styled(PageLayout, {
  base: {
    background: "background.strong",
  },
});

const StyledPageContainer = styled(PageContainer, {
  base: {
    position: "relative",
    zIndex: "[1]",
    gap: "xxlarge",
  },
});

const TitleRow = styled("div", {
  base: {
    display: "flex",
    alignItems: "center",
    gap: "xsmall",
  },
});

const ListSection = styled("section", {
  base: {
    display: "flex",
    maxWidth: "surface.pageMax",
    flexDirection: "column",
    gap: "medium",
  },
});

const InfoWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "medium",
  },
});

const HeadingWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xsmall",
  },
});

const SortWrapper = styled("div", {
  base: {
    display: "flex",
    gap: "medium",
    alignItems: "flex-end",
    marginLeft: "auto",
  },
});

const containsFolder = (folder: GQLFolderFragment | GQLSharedFolderFragment): boolean => {
  return (
    !!folder.subfolders.find((subfolder) => containsFolder(subfolder as GQLFolderFragment)) ||
    folder.resources.length > 0
  );
};

export const SharedFolderPage = () => {
  const { folderId } = useParams();

  if (!isUuid(folderId)) return <NotFoundPage />;

  return (
    <Suspense fallback={<PageRainbowSpinner />}>
      <SharedFolderPageContent />
    </Suspense>
  );
};

const SharedFolderPageContent = () => {
  const { folderId = "" } = useParams();
  const [params] = useStableSearchParams();
  const { t } = useTranslation();
  const foldersHeadingId = useId();
  const resourcesHeadingId = useId();
  const { authenticated } = useContext(AuthContext);

  const sharedFolderQuery = useSuspenseQuery(sharedFolderQueryDef, {
    variables: { id: folderId },
  });

  const metaQuery = useSuspenseQuery(
    myNdlaResourceMetaSearchQuery,
    !sharedFolderQuery.data?.sharedFolder || sharedFolderQuery.data.sharedFolder?.resources?.length === 0
      ? skipToken
      : {
          variables: {
            resources: sharedFolderQuery.data.sharedFolder.resources.map((res) => ({
              id: res.resourceId,
              path: res.path,
              resourceType: res.resourceType,
            })),
          },
        },
  );

  const keyedData = keyBy(metaQuery.data?.myNdlaResourceMetaSearch ?? [], (resource) =>
    keyId(resource.type, resource.id),
  );
  const metaWithMetaImage = metaQuery.data?.myNdlaResourceMetaSearch?.find((d) => !!d.metaImage?.url);

  const getResourceMetaPath = (resource: GQLMyNdlaResourceFragment, resourceMeta: any) =>
    resourceMeta &&
    resourceMeta?.resourceTypes.length < 1 &&
    (resource.resourceType === "article" || resource.resourceType === "learningpath")
      ? `/${resource.resourceType}${resource.resourceType === "learningpath" ? "s" : ""}/${resource.resourceId}`
      : resource.path;

  if (sharedFolderQuery.error || !sharedFolderQuery.data?.sharedFolder) {
    return (
      <DefaultErrorMessagePage
        error={
          sharedFolderQuery.error ??
          new NDLAError("Missing sharedFolder in sharedFolder query response for SharedFolderPage")
        }
      />
    );
  }

  const folder = sharedFolderQuery.data.sharedFolder;

  const sortedResources = sortAndFilterResources(params, keyedData, folder.resources);

  return (
    <StyledLayout>
      <FavoritesHeart position="top" />
      <StyledPageContainer asChild consumeCss>
        <main>
          <PageTitle title={folder.name} useLocationForCustomPath={true} />
          <SocialMediaMetadata
            type="website"
            title={folder.name}
            imageUrl={metaWithMetaImage?.metaImage?.url}
            description={folder.description ?? t("myNdla.sharedFolder.description")}
            useLocationForCanonicalPath={true}
          >
            <RobotsMeta />
          </SocialMediaMetadata>
          <InfoWrapper>
            <HeadingWrapper>
              <TitleRow>
                <FolderUserLine size="large" />
                <MyNdlaTitle title={folder.name} />
              </TitleRow>
              <Text textStyle="label.medium" color="text.subtle">
                {t("myNdla.sharedFolder.sharedBy", {
                  sharedBy: folder.owner?.name ?? t("myNdla.folder.professional"),
                })}
              </Text>
            </HeadingWrapper>
            <Text textStyle="label.large">{folder.description ?? t("myNdla.folder.defaultPageDescription")}</Text>
          </InfoWrapper>
          <HStack gap="xsmall">
            <CopyFolderModal folder={folder}>
              <Button variant="secondary">{t("myNdla.folder.copy")}</Button>
            </CopyFolderModal>
            <SaveLink folder={folder} />
            {!!authenticated && (
              <SafeLinkButton to={routes.folderPrint(folder.id)} variant="secondary">
                {t("myNdla.folder.sharing.button.print")}
              </SafeLinkButton>
            )}
          </HStack>
          {!!folder.subfolders.length && (
            <ListSection>
              <Heading asChild consumeCss textStyle="heading.small" id={foldersHeadingId}>
                <h2>{t("myNdla.folder.folders")}</h2>
              </Heading>
              <BlockWrapper aria-labelledby={foldersHeadingId}>
                {folder.subfolders.map((subFolder) =>
                  containsFolder(subFolder as GQLSharedFolderFragment) ? (
                    <li key={`folder-${subFolder.id}`}>
                      <Folder folder={subFolder as GQLSharedFolderFragment} link={routes.folder(subFolder.id)} />
                    </li>
                  ) : null,
                )}
              </BlockWrapper>
            </ListSection>
          )}
          {!!folder.resources.length && (
            <ListSection>
              <Heading asChild consumeCss textStyle="heading.small" id={resourcesHeadingId}>
                <h2>{t("myNdla.folder.resources")}</h2>
              </Heading>
              <SortWrapper>
                <ResourceSortOption />
              </SortWrapper>
              <BlockWrapper aria-labelledby={resourcesHeadingId}>
                {sortedResources.map((resource) => {
                  const resourceMeta = keyedData[keyId(resource.resourceType, resource.resourceId)];
                  return resourceMeta ? (
                    <li key={resource.id}>
                      <ListResource
                        id={resource.id}
                        resourceImage={{
                          src: resourceMeta?.metaImage?.url,
                          alt: "",
                        }}
                        link={getResourceMetaPath(resource, resourceMeta)}
                        storedResourceType={resource.resourceType}
                        resourceTypes={resourceMeta.resourceTypes}
                        traits={
                          resourceMeta?.__typename === "MyNdlaArticleResourceMeta" ? resourceMeta.traits : undefined
                        }
                        title={resourceMeta ? resourceMeta.title : t("myNdla.sharedFolder.resourceRemovedTitle")}
                      />
                    </li>
                  ) : null;
                })}
              </BlockWrapper>
            </ListSection>
          )}
          <MessageBox variant="warning">
            <InformationLine />
            <Text fontWeight="bold">
              {t("myNdla.sharedFolder.shared", {
                sharedBy: folder.owner?.name ?? t("myNdla.folder.professional"),
                interpolation: { escapeValue: false },
              })}
            </Text>
          </MessageBox>
        </main>
      </StyledPageContainer>
      <FavoritesHeart position="bottom" />
    </StyledLayout>
  );
};

export default SharedFolderPage;
