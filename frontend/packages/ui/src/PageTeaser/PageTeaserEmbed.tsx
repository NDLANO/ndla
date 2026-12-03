/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { breakpoints } from "@ndla/core";
import { Image } from "@ndla/primitives";
import type { PageTeaserMetaData } from "@ndla/types-embed";
import parse from "html-react-parser";
import type { ReactNode } from "react";
import { getPossiblyRelativeUrl } from "../utils/relativeUrl";
import { PageTeaser } from "./PageTeaser";

interface Props {
  embed: PageTeaserMetaData;
  path?: string;
  children?: ReactNode;
}

export const PageTeaserEmbed = ({ embed, path, children }: Props) => {
  const { embedData } = embed;
  const image = embed.status === "success" ? embed.data.image : undefined;

  return (
    <PageTeaser
      title={parse(embedData.title)}
      headingLevel={embedData.headingLevel}
      imageSide={embedData.imageSide}
      background={embedData.background}
      image={
        image ? (
          <Image
            src={image.image.imageUrl}
            alt={embedData.alt ?? ""}
            variants={image.image.variants}
            sizes={`(min-width: ${breakpoints.desktop}) 540px, 100vw`}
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
    </PageTeaser>
  );
};
