/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { CallToActionSectionEmbedData } from "@ndla/types-embed";
import type { Descendant } from "slate";

export interface CallToActionSectionElement {
  type: "call-to-action-section";
  data?: CallToActionSectionEmbedData;
  isFirstEdit?: boolean;
  children: Descendant[];
}

export const CALL_TO_ACTION_SECTION_ELEMENT_TYPE = "call-to-action-section";
export const CALL_TO_ACTION_SECTION_PLUGIN = "call-to-action-section";
