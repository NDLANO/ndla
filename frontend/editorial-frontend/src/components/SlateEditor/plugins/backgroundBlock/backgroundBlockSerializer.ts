/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { createDataAttributes, createHtmlTag, createSerializer, parseElementAttributes } from "@ndla/editor";
import { jsx as slatejsx } from "slate-hyperscript";
import { BACKGROUND_BLOCK_ELEMENT_TYPE, type BackgroundBlockElement } from "./backgroundBlockTypes";
import { isBackgroundBlockElement } from "./queries";

export const backgroundBlockSerializer = createSerializer({
  deserialize: (el, children) => {
    if (el.tagName.toLowerCase() !== "div") return;
    if (el.dataset.type !== BACKGROUND_BLOCK_ELEMENT_TYPE) return;
    const { variant } = parseElementAttributes(Array.from(el.attributes));
    const data: BackgroundBlockElement["data"] = { variant: variant === "colored" ? "colored" : "neutral" };
    return slatejsx("element", { type: BACKGROUND_BLOCK_ELEMENT_TYPE, data }, children);
  },
  serialize: (node, children) => {
    if (!isBackgroundBlockElement(node)) return;
    const data = createDataAttributes({
      type: BACKGROUND_BLOCK_ELEMENT_TYPE,
      variant: node.data?.variant ?? "neutral",
    });
    return createHtmlTag({ tag: "div", data, children });
  },
});
