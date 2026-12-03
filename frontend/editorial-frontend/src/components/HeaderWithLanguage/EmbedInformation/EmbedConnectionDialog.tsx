/**
 * Copyright (c) 2026-present, NDLA.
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
import { useTranslation } from "react-i18next";
import { routes } from "../../../util/routeHelpers";
import { DialogCloseButton } from "../../DialogCloseButton";
import ListResource from "../../Form/ListResource";

export type EmbedType = "image" | "audio" | "concept" | "gloss" | "article";

// Drafts and published articles share id, so treat them as the same resource when deduplicating.
export const getResourceKey = (result: MultiSearchSummaryDTO) =>
  `${result.resultType === "article" ? "draft" : result.resultType}-${result.id}`;

export const mergeResults = (drafts: MultiSearchSummaryDTO[], published: MultiSearchSummaryDTO[]) => {
  const seen = new Set(drafts.map(getResourceKey));
  return drafts.concat(published.filter((result) => !seen.has(getResourceKey(result))));
};

// Concepts come either from concept-api or from search-api, depending on where usages were looked up.
type ConceptUsage = ConceptSummaryDTO | MultiSearchSummaryDTO;

const isGloss = (concept: ConceptUsage) =>
  "conceptType" in concept ? concept.conceptType === "gloss" : concept.learningResourceType === "gloss";

interface Props {
  type: EmbedType;
  articles: MultiSearchSummaryDTO[];
  concepts?: ConceptUsage[];
}

export const EmbedConnectionDialog = ({ type, articles, concepts }: Props) => {
  const { i18n, t } = useTranslation();

  if (!articles.length && !concepts?.length) {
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
                count: articles.length,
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
                    isGloss(element)
                      ? routes.gloss.edit(element.id, i18n.language)
                      : routes.concept.edit(element.id, i18n.language)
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
