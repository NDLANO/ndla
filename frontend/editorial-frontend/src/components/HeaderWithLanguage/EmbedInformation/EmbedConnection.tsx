/**
 * Copyright (c) 2021-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { MultiSearchSummaryDTO } from "@ndla/types-backend/search-api";
import { useEffect } from "react";
import { searchDraft, searchPublic } from "../../../modules/search/searchApi";
import { EmbedConnectionDialog, type EmbedType, mergeResults } from "./EmbedConnectionDialog";

interface Props {
  id?: number;
  type: EmbedType;
  usages: MultiSearchSummaryDTO[];
  setUsages: (usages: MultiSearchSummaryDTO[]) => void;
}

type SearchEmbedTypes = "image" | "audio" | "concept" | "gloss" | "content-link" | "related-content";

const convertToSearchEmbedTypes = (embedType: EmbedType): SearchEmbedTypes[] => {
  switch (embedType) {
    case "article":
      return ["content-link", "related-content"];
    case "gloss":
      return ["concept"];
    default:
      return [embedType];
  }
};

const EmbedConnection = ({ id, type, usages, setUsages }: Props) => {
  useEffect(() => {
    let shouldUpdateState = true;
    if (id) {
      const embedId = type === "article" ? `article:${id}` : id.toString();
      const embedResource = convertToSearchEmbedTypes(type);
      Promise.allSettled([
        searchDraft({
          embedId,
          embedResource,
          pageSize: 50,
          resultTypes: ["draft", "concept", "learningpath"],
        }),
        searchPublic({
          embedId,
          embedResource,
          pageSize: 50,
          license: "all",
          resultTypes: ["article"],
        }),
      ]).then(([draftResult, publishedResult]) => {
        if (!shouldUpdateState) return;
        const drafts = draftResult.status === "fulfilled" ? draftResult.value.results : [];
        const published = publishedResult.status === "fulfilled" ? publishedResult.value.results : [];
        setUsages(mergeResults(drafts, published));
      });
    }

    return () => {
      shouldUpdateState = false;
    };
  }, [id, type, setUsages]);

  return <EmbedConnectionDialog type={type} usages={usages} />;
};

export default EmbedConnection;
