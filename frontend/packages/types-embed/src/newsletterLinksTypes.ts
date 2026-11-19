/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { MetaData } from "./baseTypes";
import type { NewsletterLinkEmbedAttributes, NewsletterLinksEmbedAttributes } from "./generated/embedAttributes";

export type NewsletterLinksEmbedData = NewsletterLinksEmbedAttributes;

export type NewsletterLinksMetaData = MetaData<NewsletterLinksEmbedData, undefined>;

export type NewsletterLinkEmbedData = NewsletterLinkEmbedAttributes;

export type NewsletterLinkMetaData = MetaData<NewsletterLinkEmbedData, undefined>;
