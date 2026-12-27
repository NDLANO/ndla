/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { QuoteSectionEmbedData } from "@ndla/types-embed";
import type { Descendant } from "slate";

export interface QuoteSectionElement {
  type: "quote-section";
  data?: QuoteSectionEmbedData;
  isFirstEdit?: boolean;
  children: Descendant[];
}

export const QUOTE_SECTION_ELEMENT_TYPE = "quote-section";
export const QUOTE_SECTION_PLUGIN = "quote-section";
