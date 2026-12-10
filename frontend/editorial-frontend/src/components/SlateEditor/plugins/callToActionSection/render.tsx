/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Editor } from "slate";
import { SlateCallToActionSection } from "./SlateCallToActionSection";
import { CALL_TO_ACTION_SECTION_ELEMENT_TYPE } from "./types";

export const callToActionSectionRenderer = (editor: Editor) => {
  const { renderElement } = editor;
  editor.renderElement = ({ attributes, children, element }) => {
    if (element.type === CALL_TO_ACTION_SECTION_ELEMENT_TYPE) {
      return (
        <SlateCallToActionSection editor={editor} element={element} attributes={attributes}>
          {children}
        </SlateCallToActionSection>
      );
    }
    return renderElement?.({ attributes, children, element });
  };
  return editor;
};
