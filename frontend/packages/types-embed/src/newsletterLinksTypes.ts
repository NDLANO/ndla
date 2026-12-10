/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { MetaData } from "./baseTypes";

export interface NewsletterLinksEmbedData {
  resource: "newsletter-links";
  title: string;
}

export type NewsletterLinksMetaData = MetaData<NewsletterLinksEmbedData, undefined>;

export interface NewsletterLinkEmbedData {
  resource: "newsletter-link";
  title: string;
  url: string;
  date?: string;
  description?: string;
}

export type NewsletterLinkMetaData = MetaData<NewsletterLinkEmbedData, undefined>;
