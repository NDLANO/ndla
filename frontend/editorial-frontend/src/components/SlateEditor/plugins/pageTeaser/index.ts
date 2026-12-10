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
  LIST_ELEMENT_TYPE,
  type NormalizerConfig,
  PARAGRAPH_ELEMENT_TYPE,
  parseElementAttributes,
} from "@ndla/editor";
import { jsx as slatejsx } from "slate-hyperscript";
import { afterOrBeforeTextBlockElement } from "../../utils/normalizationHelpers";
import { TYPE_NDLA_EMBED } from "../embed/types";
import { isPageTeaserElement } from "./queries";
import { PAGE_TEASER_ELEMENT_TYPE, PAGE_TEASER_PLUGIN } from "./types";

export const pageTeaserSerializer = createSerializer({
  deserialize(el, children) {
    if (el.tagName.toLowerCase() !== TYPE_NDLA_EMBED) return;
    const embedAttributes = parseElementAttributes(Array.from(el.attributes));
    if (embedAttributes.resource !== PAGE_TEASER_ELEMENT_TYPE) return;
    return slatejsx("element", { type: PAGE_TEASER_ELEMENT_TYPE, data: embedAttributes }, children);
  },
  serialize(node, children) {
    if (!isPageTeaserElement(node)) return;
    if (!node.data) return "<deleteme></deleteme>";
    const data = createDataAttributes(node.data);
    return createHtmlTag({ tag: TYPE_NDLA_EMBED, data, children, bailOnEmpty: true });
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
  nodes: {
    allowed: [PARAGRAPH_ELEMENT_TYPE, LIST_ELEMENT_TYPE],
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
};

export const pageTeaserPlugin = createPlugin({
  name: PAGE_TEASER_PLUGIN,
  type: PAGE_TEASER_ELEMENT_TYPE,
  normalize: (editor, node, path, logger) => {
    if (!isPageTeaserElement(node)) return false;
    return defaultNormalizer(editor, node, path, normalizerConfig, logger);
  },
});
