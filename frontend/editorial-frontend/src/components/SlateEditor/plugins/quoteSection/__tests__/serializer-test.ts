/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Element } from "slate";
import { blockContentToEditorValue, blockContentToHTML } from "../../../../../util/articleContentConverter";
import { QUOTE_SECTION_ELEMENT_TYPE } from "../types";

describe("quote section serializing", () => {
  const html =
    '<section><ndlaembed data-resource="quote-section" data-quote="A clear goal" data-language="nn" data-caption="Strategy 2032"></ndlaembed></section>';

  test("deserializes the quote data", () => {
    const [section] = blockContentToEditorValue(html) as Element[];
    const quote = section?.children.find((child) => (child as Element).type === QUOTE_SECTION_ELEMENT_TYPE);
    expect(quote).toMatchObject({
      type: QUOTE_SECTION_ELEMENT_TYPE,
      data: { resource: "quote-section", quote: "A clear goal", language: "nn", caption: "Strategy 2032" },
    });
  });

  test("round trips", () => {
    expect(blockContentToHTML(blockContentToEditorValue(html))).toMatch(html);
  });
});
