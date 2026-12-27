/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Editor } from "slate";
import { SlatePageTeaser } from "./SlatePageTeaser";
import { PAGE_TEASER_ELEMENT_TYPE } from "./types";

export const pageTeaserRenderer = (editor: Editor) => {
  const { renderElement } = editor;
  editor.renderElement = ({ attributes, children, element }) => {
    if (element.type === PAGE_TEASER_ELEMENT_TYPE) {
      return (
        <SlatePageTeaser editor={editor} element={element} attributes={attributes}>
          {children}
        </SlatePageTeaser>
      );
    }
    return renderElement?.({ attributes, children, element });
  };
  return editor;
};
