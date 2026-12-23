/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Editor, Element, Node, type Path, Transforms } from "slate";
import { jsx as slatejsx } from "slate-hyperscript";
import { isImageSliderElement } from "./queries";
import { IMAGE_SLIDER_ELEMENT_TYPE } from "./types";

export const defaultImageSliderBlock = () => slatejsx("element", { type: IMAGE_SLIDER_ELEMENT_TYPE }, [{ text: "" }]);

/**
 * Inserts a slide in the slider. An empty slider only holds an empty text node. It is removed when the first slide is
 * added, since text nodes in front of blocks are not valid.
 */
export const insertSlide = (editor: Editor, sliderPath: Path, slide: Element, index?: number) => {
  const slider = Node.get(editor, sliderPath);
  if (!isImageSliderElement(slider)) return;
  const slideCount = slider.children.filter((child) => Element.isElement(child)).length;
  const isEmpty = slideCount === 0;
  const at = sliderPath.concat(isEmpty ? 0 : Math.min(index ?? slideCount, slideCount));

  Editor.withoutNormalizing(editor, () => {
    Transforms.insertNodes(editor, slide, { at, select: false });
    if (isEmpty) {
      Transforms.removeNodes(editor, { at: sliderPath.concat(1) });
    }
  });
};
