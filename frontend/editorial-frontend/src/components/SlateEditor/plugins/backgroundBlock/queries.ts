/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { isElementOfType } from "@ndla/editor";
import type { Node } from "slate";
import { BACKGROUND_BLOCK_ELEMENT_TYPE } from "./backgroundBlockTypes";

export const isBackgroundBlockElement = (node: Node | undefined) =>
  isElementOfType(node, BACKGROUND_BLOCK_ELEMENT_TYPE);
