/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { NewsletterLinkMetaData, NewsletterLinksMetaData } from "@ndla/types-embed";
import parse from "html-react-parser";
import type { ReactNode } from "react";
import { getPossiblyRelativeUrl } from "../utils/relativeUrl";
import { NewsletterLink } from "./NewsletterLink";
import { NewsletterLinks } from "./NewsletterLinks";

interface NewsletterLinksEmbedProps {
  embed: NewsletterLinksMetaData;
  children?: ReactNode;
}

export const NewsletterLinksEmbed = ({ embed, children }: NewsletterLinksEmbedProps) => (
  <NewsletterLinks title={parse(embed.embedData.title)}>{children}</NewsletterLinks>
);

interface NewsletterLinkEmbedProps {
  embed: NewsletterLinkMetaData;
  path?: string;
  articleLanguage?: string;
}

export const NewsletterLinkEmbed = ({ embed, path, articleLanguage }: NewsletterLinkEmbedProps) => {
  const { title, url, date, description } = embed.embedData;
  return (
    <NewsletterLink
      title={parse(title)}
      url={getPossiblyRelativeUrl(url, path)}
      date={date}
      description={description}
      language={articleLanguage}
    />
  );
};
