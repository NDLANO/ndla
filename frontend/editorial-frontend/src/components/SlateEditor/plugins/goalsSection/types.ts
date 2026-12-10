/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { GoalCardEmbedData, GoalsSectionEmbedData } from "@ndla/types-embed";
import type { Descendant } from "slate";

export interface GoalsSectionElement {
  type: "goals-section";
  data?: GoalsSectionEmbedData;
  isFirstEdit?: boolean;
  children: Descendant[];
}

export interface GoalCardElement {
  type: "goal-card";
  data?: GoalCardEmbedData;
  isFirstEdit?: boolean;
  children: Descendant[];
}

export const GOALS_SECTION_ELEMENT_TYPE = "goals-section";
export const GOALS_SECTION_PLUGIN = "goals-section";
export const GOAL_CARD_ELEMENT_TYPE = "goal-card";
export const GOAL_CARD_PLUGIN = "goal-card";
