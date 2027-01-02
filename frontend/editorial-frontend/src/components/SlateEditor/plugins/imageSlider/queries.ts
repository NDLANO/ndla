/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { isElementOfType } from "@ndla/editor";
import type { Node } from "slate";
import { IMAGE_SLIDER_ELEMENT_TYPE } from "./types";

export const isImageSliderElement = (node: Node | undefined) => isElementOfType(node, IMAGE_SLIDER_ELEMENT_TYPE);
