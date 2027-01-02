/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Descendant } from "slate";

export const IMAGE_SLIDER_ELEMENT_TYPE = "image-slider";
export const IMAGE_SLIDER_PLUGIN = "image-slider";

export interface ImageSliderElement {
  type: "image-slider";
  children: Descendant[];
}
