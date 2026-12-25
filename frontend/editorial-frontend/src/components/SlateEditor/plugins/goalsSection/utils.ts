/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { LIST_ELEMENT_TYPE, LIST_ITEM_ELEMENT_TYPE } from "@ndla/editor";
import { jsx as slatejsx } from "slate-hyperscript";
import { defaultParagraphBlock } from "../paragraph/utils";
import { GOAL_CARD_ELEMENT_TYPE, GOALS_SECTION_ELEMENT_TYPE } from "./types";

export const defaultBulletedList = () =>
  slatejsx(
    "element",
    { type: LIST_ELEMENT_TYPE, listType: "bulleted-list", data: {} },
    slatejsx("element", { type: LIST_ITEM_ELEMENT_TYPE }, defaultParagraphBlock()),
  );

export const defaultGoalCardBlock = (isFirstEdit = true) =>
  slatejsx("element", { type: GOAL_CARD_ELEMENT_TYPE, isFirstEdit }, defaultBulletedList());

export const defaultGoalsSectionBlock = () =>
  slatejsx("element", { type: GOALS_SECTION_ELEMENT_TYPE, isFirstEdit: true }, defaultGoalCardBlock(false));
