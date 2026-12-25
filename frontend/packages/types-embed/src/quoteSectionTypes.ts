/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { MetaData } from "./baseTypes";

export interface QuoteSectionEmbedData {
  resource: "quote-section";
  quote: string;
  language?: string;
  caption?: string;
}

export type QuoteSectionMetaData = MetaData<QuoteSectionEmbedData, undefined>;
