/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Editor } from "slate";
import { SlateGoalCard } from "./SlateGoalCard";
import { SlateGoalsSection } from "./SlateGoalsSection";
import { GOAL_CARD_ELEMENT_TYPE, GOALS_SECTION_ELEMENT_TYPE } from "./types";

export const goalsSectionRenderer = (editor: Editor) => {
  const { renderElement } = editor;
  editor.renderElement = ({ attributes, children, element }) => {
    if (element.type === GOALS_SECTION_ELEMENT_TYPE) {
      return (
        <SlateGoalsSection editor={editor} element={element} attributes={attributes}>
          {children}
        </SlateGoalsSection>
      );
    }
    if (element.type === GOAL_CARD_ELEMENT_TYPE) {
      return (
        <SlateGoalCard editor={editor} element={element} attributes={attributes}>
          {children}
        </SlateGoalCard>
      );
    }
    return renderElement?.({ attributes, children, element });
  };
  return editor;
};
