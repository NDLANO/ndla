/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { breakpoints } from "@ndla/core";
import { Image } from "@ndla/primitives";
import type { GoalCardMetaData, GoalsSectionMetaData } from "@ndla/types-embed";
import parse from "html-react-parser";
import type { ReactNode } from "react";
import { getPossiblyRelativeUrl } from "../utils/relativeUrl";
import { GoalCard } from "./GoalCard";
import { GoalsSection } from "./GoalsSection";

interface GoalsSectionEmbedProps {
  embed: GoalsSectionMetaData;
  children?: ReactNode;
}

export const GoalsSectionEmbed = ({ embed, children }: GoalsSectionEmbedProps) => (
  <GoalsSection
    title={parse(embed.embedData.title)}
    description={embed.embedData.description ? parse(embed.embedData.description) : undefined}
  >
    {children}
  </GoalsSection>
);

interface GoalCardEmbedProps {
  embed: GoalCardMetaData;
  path?: string;
  children?: ReactNode;
}

export const GoalCardEmbed = ({ embed, path, children }: GoalCardEmbedProps) => {
  const { embedData } = embed;
  const image = embed.status === "success" ? embed.data.image : undefined;

  return (
    <GoalCard
      title={parse(embedData.title)}
      label={embedData.label}
      image={
        image ? (
          <Image
            src={image.image.imageUrl}
            alt={embedData.alt ?? ""}
            variants={image.image.variants}
            sizes={`(min-width: ${breakpoints.desktop}) 365px, 100vw`}
            width={image.image.dimensions?.width}
            height={image.image.dimensions?.height}
          />
        ) : undefined
      }
      link={
        embedData.url
          ? { url: getPossiblyRelativeUrl(embedData.url, path), text: parse(embedData.urlText ?? "") }
          : undefined
      }
    >
      {children}
    </GoalCard>
  );
};
