/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { NewsletterLinkEmbedData, NewsletterLinksEmbedData } from "@ndla/types-embed";
import type { Descendant } from "slate";

export interface NewsletterLinksElement {
  type: "newsletter-links";
  data?: NewsletterLinksEmbedData;
  isFirstEdit?: boolean;
  children: Descendant[];
}

export interface NewsletterLinkElement {
  type: "newsletter-link";
  data?: NewsletterLinkEmbedData;
  isFirstEdit?: boolean;
  children: Descendant[];
}

export const NEWSLETTER_LINKS_ELEMENT_TYPE = "newsletter-links";
export const NEWSLETTER_LINK_ELEMENT_TYPE = "newsletter-link";
