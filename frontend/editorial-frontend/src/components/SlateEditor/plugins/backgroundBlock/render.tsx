/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Editor } from "slate";
import { BACKGROUND_BLOCK_ELEMENT_TYPE } from "./backgroundBlockTypes";
import { SlateBackgroundBlock } from "./SlateBackgroundBlock";

export const backgroundBlockRenderer = (editor: Editor) => {
  const { renderElement } = editor;
  editor.renderElement = ({ attributes, children, element }) => {
    if (element.type === BACKGROUND_BLOCK_ELEMENT_TYPE) {
      return (
        <SlateBackgroundBlock editor={editor} element={element} attributes={attributes}>
          {children}
        </SlateBackgroundBlock>
      );
    }
    return renderElement?.({ attributes, children, element });
  };

  return editor;
};
