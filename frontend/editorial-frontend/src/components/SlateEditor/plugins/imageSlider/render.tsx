/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Editor } from "slate";
import { SlateImageSlider } from "./SlateImageSlider";
import { IMAGE_SLIDER_ELEMENT_TYPE } from "./types";

export const imageSliderRenderer = (editor: Editor) => {
  const { renderElement } = editor;
  editor.renderElement = ({ attributes, children, element }) => {
    if (element.type === IMAGE_SLIDER_ELEMENT_TYPE) {
      return (
        <SlateImageSlider editor={editor} element={element} attributes={attributes}>
          {children}
        </SlateImageSlider>
      );
    } else return renderElement?.({ attributes, children, element });
  };

  return editor;
};
