/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { FileListLine } from "@ndla/icons";
import { tDynamic } from "@ndla/locales";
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

const getEditUrl = (result: MultiSearchSummaryDTO, locale: string) => {
  switch (result.resultType) {
    case "learningpath":
      return routes.learningpath.edit(result.id, locale);
    case "concept":
      return result.learningResourceType === "gloss"
        ? routes.gloss.edit(result.id, locale)
        : routes.concept.edit(result.id, locale);
    default:
      return routes.editArticle(result.id, result.learningResourceType ?? "standard", locale);
  }
};

interface Props {
  type: EmbedType;
  usages: MultiSearchSummaryDTO[];
}

export const EmbedConnectionDialog = ({ type, usages }: Props) => {
  const { i18n, t } = useTranslation();

  if (!usages.length) {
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
            {t("form.embedConnections.sectionTitle", {
              resource: t(`form.embedConnections.type.${type}`),
            })}{" "}
            <em>({t("form.embedConnections.resources", { count: usages.length })})</em>
          </Text>
          {usages.map((element) => (
            <ListResource
              key={getResourceKey(element)}
              title={element.title.title}
              description={tDynamic(t, `contentTypes.${element.learningResourceType ?? "standard"}`)}
              metaImage={element.metaImage}
              url={getEditUrl(element, i18n.language)}
            />
          ))}
        </DialogBody>
      </DialogContent>
    </DialogRoot>
  );
};
