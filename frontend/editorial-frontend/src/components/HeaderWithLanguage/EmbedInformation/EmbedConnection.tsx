/**
 * Copyright (c) 2021-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { FileListLine } from "@ndla/icons";
import {
  DialogBody,
  DialogContent,
  DialogHeader,
  DialogRoot,
  DialogTitle,
  DialogTrigger,
  IconButton,
  Text,
} from "@ndla/primitives";
import type { ConceptSummaryDTO } from "@ndla/types-backend/concept-api";
import type { MultiSearchSummaryDTO } from "@ndla/types-backend/search-api";
import { useEffect } from "react";
import { useTranslation } from "react-i18next";
import { postSearchConcepts } from "../../../modules/concept/conceptApi";
import { searchDraft, searchPublic } from "../../../modules/search/searchApi";
import { routes } from "../../../util/routeHelpers";
import { DialogCloseButton } from "../../DialogCloseButton";
import ListResource from "../../Form/ListResource";

type EmbedType = "image" | "audio" | "concept" | "gloss" | "article";

interface Props {
  id?: number;
  type: EmbedType;
  articles: MultiSearchSummaryDTO[];
  setArticles: (articles: MultiSearchSummaryDTO[]) => void;
  concepts?: ConceptSummaryDTO[];
  setConcepts?: (concepts: ConceptSummaryDTO[]) => void;
}

// Blocks that reference an image in data-image-id. Search indexes the image id under the block's own resource.
const imageBlockTypes = [
  "campaign-block",
  "contact-block",
  "key-figure",
  "pitch",
  "page-teaser",
  "goal-card",
  "contact-card",
] as const;

type SearchEmbedTypes =
  | "image"
  | "audio"
  | "concept"
  | "gloss"
  | "content-link"
  | "related-content"
  | (typeof imageBlockTypes)[number];

const convertToSearchEmbedTypes = (embedType: EmbedType): SearchEmbedTypes[] => {
  switch (embedType) {
    case "article":
      return ["content-link", "related-content"];
    case "gloss":
      return ["concept"];
    case "image":
      return ["image", ...imageBlockTypes];
    default:
      return [embedType];
  }
};

// Drafts and published articles share id, so treat them as the same resource when deduplicating.
const getResourceKey = (result: MultiSearchSummaryDTO) =>
  `${result.resultType === "article" ? "draft" : result.resultType}-${result.id}`;

const mergeResults = (drafts: MultiSearchSummaryDTO[], published: MultiSearchSummaryDTO[]) => {
  const seen = new Set(drafts.map(getResourceKey));
  return drafts.concat(published.filter((result) => !seen.has(getResourceKey(result))));
};

const EmbedConnection = ({ id, type, articles, setArticles, concepts, setConcepts }: Props) => {
  const { i18n, t } = useTranslation();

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
        setArticles(mergeResults(drafts, published));
      });
      if (type === "image" || type === "audio") {
        postSearchConcepts({
          embedId: id.toString(),
          embedResource: convertToSearchEmbedTypes(type),
          pageSize: 50,
        }).then((result) => {
          if (shouldUpdateState) setConcepts?.(result.results);
        });
      }
    }

    return () => {
      shouldUpdateState = false;
    };
  }, [id, type, setArticles, setConcepts]);

  if (!articles?.length && !concepts?.length) {
    return null;
  }

  return (
    <DialogRoot>
      <DialogTrigger asChild>
        <IconButton
          size="small"
          variant="tertiary"
          aria-label={t(`form.embedConnections.info.${type}`)}
          title={t(`form.embedConnections.info.${type}`)}
        >
          <FileListLine />
        </IconButton>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>
            {t("form.embedConnections.title", {
              resource: t(`form.embedConnections.type.${type}`),
            })}
          </DialogTitle>
          <DialogCloseButton />
        </DialogHeader>
        <DialogBody>
          <Text>
            {t("form.embedConnections.sectionTitleArticle", {
              resource: t(`form.embedConnections.type.${type}`),
            })}{" "}
            <em>
              (
              {t("form.embedConnections.articles", {
                count: articles ? articles.length : 0,
              })}
              )
            </em>
          </Text>
          {articles.map((element) => (
            <ListResource
              key={getResourceKey(element)}
              title={element.title.title}
              metaImage={element.metaImage}
              url={routes.editArticle(element.id, element.learningResourceType ?? "standard", i18n.language)}
            />
          ))}
          {(type === "image" || type === "audio") && (
            <>
              <Text>
                {t("form.embedConnections.sectionTitleConcept", {
                  resource: t(`form.embedConnections.type.${type}`),
                })}{" "}
                <em>
                  (
                  {t("form.embedConnections.concepts", {
                    count: concepts ? concepts.length : 0,
                  })}
                  )
                </em>
              </Text>
              {concepts?.map((element) => (
                <ListResource
                  key={element.id}
                  title={element.title.title}
                  url={
                    element.conceptType === "concept"
                      ? routes.concept.edit(element.id, i18n.language)
                      : routes.gloss.edit(element.id, i18n.language)
                  }
                />
              ))}
            </>
          )}
        </DialogBody>
      </DialogContent>
    </DialogRoot>
  );
};

export default EmbedConnection;
