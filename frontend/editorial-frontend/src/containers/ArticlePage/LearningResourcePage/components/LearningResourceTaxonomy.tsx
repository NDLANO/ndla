/**
 * Copyright (c) 2016-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Spinner, Text } from "@ndla/primitives";
import type { ArticleDTO } from "@ndla/types-backend/draft-api";
import type { NodeType, ResourceType, TaxonomyContext } from "@ndla/types-backend/taxonomy-api";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { memo } from "react";
import { useTranslation } from "react-i18next";
import { TaxonomyBlock } from "../../../../components/Taxonomy/TaxonomyBlock";
import { TaxonomyConnections } from "../../../../components/Taxonomy/TaxonomyConnections";
import { TaxonomyResourceTypeSelect } from "../../../../components/Taxonomy/TaxonomyResourceTypeSelect";
import { TaxonomyVisibility } from "../../../../components/Taxonomy/TaxonomyVisibility";
import type { MinimalNodeChild } from "../../../../components/Taxonomy/types";
import { RESOURCE_TYPE_LEARNING_PATH } from "../../../../constants";
import { putNodeMutationOptions } from "../../../../modules/nodes/nodeMutations";
import { nodeQueryKeys, nodesQueryOptions } from "../../../../modules/nodes/nodeQueries";
import { resourceTypesQueryOptions } from "../../../../modules/taxonomy/resourcetypes/resourceTypesQueries";
import { versionsQueryOptions } from "../../../../modules/taxonomy/versions/versionQueries";
import { useTaxonomyVersion } from "../../../StructureVersion/TaxonomyVersionProvider";

interface Props {
  article: ArticleDTO;
  articleLanguage: string;
  hasTaxEntries: boolean;
}

const contextToPlacement = (
  nodeType: NodeType,
  context: TaxonomyContext,
  articleLanguage: string,
): MinimalNodeChild => {
  const crumb = context.breadcrumbs[articleLanguage] ?? Object.values(context.breadcrumbs)[0] ?? [];
  return {
    id: context.parentIds.at(-1) ?? "",
    breadcrumbs: crumb,
    relevanceId: context.relevanceId,
    connectionId: context.connectionId ?? "",
    isPrimary: context.isPrimary,
    path: context.path.split("/").slice(1).join("/"),
    name: crumb[crumb.length - 1] ?? "",
    metadata: {
      visible: context.isVisible,
    },
    nodeType,
    context,
  };
};

const LearningResourceTaxonomy = ({ article, articleLanguage, hasTaxEntries }: Props) => {
  const { t, i18n } = useTranslation();
  const { taxonomyVersion, isReadOnly } = useTaxonomyVersion();
  const putNodeMutation = useMutation(putNodeMutationOptions());
  const qc = useQueryClient();

  const nodesQuery = useQuery(
    nodesQueryOptions({
      contentURI: `urn:article:${article.id}`,
      taxonomyVersion,
      language: articleLanguage,
    }),
  );

  const allResourceTypesQuery = useQuery({
    ...resourceTypesQueryOptions({ language: i18n.language, taxonomyVersion }),
    select: (rts) => rts,
  });

  const node = nodesQuery.data?.[0];

  const onResourceTypeChanged = async (resourceTypes: ResourceType[]) => {
    if (!node) return;

    await putNodeMutation.mutateAsync({
      id: node.id,
      taxonomyVersion,
      body: { resourceTypes: resourceTypes.map((rt) => rt.id) },
    });

    await qc.invalidateQueries({
      queryKey: nodeQueryKeys.nodes({
        contentURI: `urn:article:${article.id}`,
        language: articleLanguage,
        taxonomyVersion,
      }),
    });
  };

  const versionsQuery = useQuery(versionsQueryOptions());

  const isPublished = article.status.current === "PUBLISHED" || article.status.other.includes("PUBLISHED");

  if (nodesQuery.isLoading || allResourceTypesQuery.isLoading || versionsQuery.isLoading) {
    return <Spinner />;
  }

  const placements = node?.contexts
    .filter((c) => c.rootId.includes("subject"))
    .map((c) => contextToPlacement(node.nodeType, c, articleLanguage))
    .toSorted((a, b) => a.breadcrumbs.join(">").localeCompare(b.breadcrumbs.join(">")));

  return (
    <TaxonomyBlock
      key={taxonomyVersion}
      nodes={nodesQuery.data ?? []}
      hasTaxEntries={hasTaxEntries}
      resourceLanguage={articleLanguage}
      resourceId={article.id}
      resourceTitle={article.title?.title ?? ""}
      resourceType="article"
      nodeType="resource"
      versions={versionsQuery.data ?? []}
    >
      {!!node && (
        <>
          <TaxonomyVisibility
            resourceType="article"
            taxonomyVersion={taxonomyVersion}
            resourceId={article.id}
            resourceLanguage={articleLanguage}
            node={node}
          />
          {!node.resourceTypes.length && <Text color="text.error">{t("errorMessage.missingResourceType")}</Text>}
          <TaxonomyResourceTypeSelect
            blacklistedResourceTypes={[RESOURCE_TYPE_LEARNING_PATH]}
            onResourceTypeChanged={onResourceTypeChanged}
            resourceTypes={allResourceTypesQuery.data ?? []}
            value={node.resourceTypes}
            disabled={isReadOnly}
          />
          <TaxonomyConnections
            taxonomyVersion={taxonomyVersion}
            type="resource"
            resourceType="article"
            language={articleLanguage}
            resourceId={article.id}
            resourceTitle={article.title?.title ?? ""}
            node={node}
            placements={placements ?? []}
            isPublished={isPublished}
          />
        </>
      )}
    </TaxonomyBlock>
  );
};

export default memo(LearningResourceTaxonomy);
