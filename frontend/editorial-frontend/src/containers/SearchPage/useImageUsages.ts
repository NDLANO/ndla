/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { MultiSearchSummaryDTO } from "@ndla/types-backend/search-api";
import { useQuery } from "@tanstack/react-query";
import { useMemo } from "react";
import { mergeResults } from "../../components/HeaderWithLanguage/EmbedInformation/EmbedConnectionDialog";
import { searchQueryOptions, searchResourcesQueryOptions } from "../../modules/search/searchQueries";

export interface ImageUsages {
  articles: MultiSearchSummaryDTO[];
  concepts: MultiSearchSummaryDTO[];
}

// Usages for all images on a result page are fetched in one request per endpoint, so the page size must
// cover every resource using any of them. The backend caps page size at 10000.
const USAGE_PAGE_SIZE = 1000;
const EMBED_RESOURCE = ["image"];

const groupByEmbedId = (results: MultiSearchSummaryDTO[]) => {
  const grouped = new Map<string, MultiSearchSummaryDTO[]>();
  results.forEach((result) => {
    result.matchedEmbedIds?.forEach((embedId) => {
      grouped.set(embedId, (grouped.get(embedId) ?? []).concat(result));
    });
  });
  return grouped;
};

/** Finds the articles, learningpaths, concepts and glosses using each of the given images. */
export const useImageUsages = (embedIds: string[]): Map<string, ImageUsages> => {
  const enabled = embedIds.length > 0;

  const draftQuery = useQuery({
    ...searchQueryOptions({
      embedIds,
      embedResource: EMBED_RESOURCE,
      pageSize: USAGE_PAGE_SIZE,
      resultTypes: ["draft", "concept", "learningpath"],
    }),
    enabled,
  });
  const publishedQuery = useQuery({
    ...searchResourcesQueryOptions({
      embedIds,
      embedResource: EMBED_RESOURCE,
      pageSize: USAGE_PAGE_SIZE,
      license: "all",
      resultTypes: ["article"],
    }),
    enabled,
  });

  return useMemo(() => {
    const draftResults = draftQuery.data?.results ?? [];
    const drafts = groupByEmbedId(draftResults.filter((result) => result.resultType !== "concept"));
    const concepts = groupByEmbedId(draftResults.filter((result) => result.resultType === "concept"));
    const published = groupByEmbedId(publishedQuery.data?.results ?? []);
    return new Map(
      embedIds.map((id) => [
        id,
        {
          articles: mergeResults(drafts.get(id) ?? [], published.get(id) ?? []),
          concepts: concepts.get(id) ?? [],
        },
      ]),
    );
  }, [embedIds, draftQuery.data, publishedQuery.data]);
};
