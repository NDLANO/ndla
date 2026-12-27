/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { PageTeaserEmbedData } from "@ndla/types-embed";
import type { Descendant } from "slate";

export interface PageTeaserElement {
  type: "page-teaser";
  data?: PageTeaserEmbedData;
  isFirstEdit?: boolean;
  children: Descendant[];
}

export const PAGE_TEASER_ELEMENT_TYPE = "page-teaser";
export const PAGE_TEASER_PLUGIN = "page-teaser";
