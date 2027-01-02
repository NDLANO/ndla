/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import {
  createDataAttributes,
  createHtmlTag,
  createPlugin,
  createSerializer,
  defaultNormalizer,
  type NormalizerConfig,
  PARAGRAPH_ELEMENT_TYPE,
} from "@ndla/editor";
import { Node, Transforms } from "slate";
import { jsx as slatejsx } from "slate-hyperscript";
import { afterOrBeforeTextBlockElement } from "../../utils/normalizationHelpers";
import { isImageElement } from "../image/queries";
import { isImageSliderElement } from "./queries";
import { IMAGE_SLIDER_ELEMENT_TYPE, IMAGE_SLIDER_PLUGIN } from "./types";

export const imageSliderSerializer = createSerializer({
  deserialize: (el, children) => {
    if (el.tagName.toLowerCase() !== "div" || el.dataset.type !== IMAGE_SLIDER_ELEMENT_TYPE) return;
    return slatejsx("element", { type: IMAGE_SLIDER_ELEMENT_TYPE }, children);
  },
  serialize: (node, children) => {
    if (!isImageSliderElement(node)) return;
    const data = createDataAttributes({ type: IMAGE_SLIDER_ELEMENT_TYPE });
    return createHtmlTag({ tag: "div", data, children });
  },
});

const normalizerConfig: NormalizerConfig = {
  previous: {
    allowed: afterOrBeforeTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
  next: {
    allowed: afterOrBeforeTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
};

export const imageSliderPlugin = createPlugin({
  name: IMAGE_SLIDER_PLUGIN,
  type: IMAGE_SLIDER_ELEMENT_TYPE,
  normalize: (editor, node, path, logger) => {
    if (!isImageSliderElement(node)) return false;

    // The slider may only contain images. A single empty text node is how Slate represents an empty slider.
    for (const [index, child] of node.children.entries()) {
      if (isImageElement(child)) continue;
      if (Node.isText(child) && child.text === "" && node.children.length === 1) continue;
      logger.log("Image slider contains something other than images, removing it.");
      Transforms.removeNodes(editor, { at: path.concat(index) });
      return true;
    }

    return defaultNormalizer(editor, node, path, normalizerConfig, logger);
  },
});
