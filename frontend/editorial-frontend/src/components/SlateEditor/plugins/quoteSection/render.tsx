/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Editor } from "slate";
import { SlateQuoteSection } from "./SlateQuoteSection";
import { QUOTE_SECTION_ELEMENT_TYPE } from "./types";

export const quoteSectionRenderer = (editor: Editor) => {
  const { renderElement } = editor;
  editor.renderElement = ({ attributes, children, element }) => {
    if (element.type === QUOTE_SECTION_ELEMENT_TYPE) {
      return (
        <SlateQuoteSection editor={editor} element={element} attributes={attributes}>
          {children}
        </SlateQuoteSection>
      );
    }
    return renderElement?.({ attributes, children, element });
  };
  return editor;
};
