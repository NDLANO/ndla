/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Descendant } from "slate";

export const BACKGROUND_BLOCK_ELEMENT_TYPE = "background-block" as const;
export const BACKGROUND_BLOCK_PLUGIN = "background-block" as const;

export type BackgroundBlockVariant = "neutral" | "colored";

export interface BackgroundBlockElement {
  type: "background-block";
  children: Descendant[];
  data?: {
    variant?: BackgroundBlockVariant;
  };
}
