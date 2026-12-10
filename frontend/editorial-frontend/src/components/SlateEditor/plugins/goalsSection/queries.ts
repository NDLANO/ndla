/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { isElementOfType } from "@ndla/editor";
import type { Node } from "slate";
import { GOAL_CARD_ELEMENT_TYPE, GOALS_SECTION_ELEMENT_TYPE } from "./types";

export const isGoalsSectionElement = (node: Node | undefined) => isElementOfType(node, GOALS_SECTION_ELEMENT_TYPE);

export const isGoalCardElement = (node: Node | undefined) => isElementOfType(node, GOAL_CARD_ELEMENT_TYPE);
