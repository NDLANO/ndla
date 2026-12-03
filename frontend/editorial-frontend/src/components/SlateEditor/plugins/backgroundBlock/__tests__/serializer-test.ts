/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { PARAGRAPH_ELEMENT_TYPE, SECTION_ELEMENT_TYPE } from "@ndla/editor";
import type { Descendant } from "slate";
import { blockContentToEditorValue, blockContentToHTML } from "../../../../../util/articleContentConverter";
import { ASIDE_ELEMENT_TYPE } from "../../aside/asideTypes";
import { BACKGROUND_BLOCK_ELEMENT_TYPE } from "../backgroundBlockTypes";

const editor: Descendant[] = [
  {
    type: SECTION_ELEMENT_TYPE,
    children: [
      { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
      {
        type: BACKGROUND_BLOCK_ELEMENT_TYPE,
        data: { variant: "colored" },
        children: [
          { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "content" }] },
          {
            type: ASIDE_ELEMENT_TYPE,
            data: { type: "factAside" },
            children: [{ type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "aside" }] }],
          },
          { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
        ],
      },
      { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
    ],
  },
];

const html =
  '<section><div data-type="background-block" data-variant="colored"><p>content</p><aside data-type="factAside"><p>aside</p></aside></div></section>';

describe("backgroundBlock serializing tests", () => {
  test("serializing", () => {
    const res = blockContentToHTML(editor);
    expect(res).toMatch(html);
  });

  test("deserializing", () => {
    const res = blockContentToEditorValue(html);
    expect(res).toEqual(editor);
  });

  test("deserializing without variant defaults to neutral", () => {
    const res = blockContentToEditorValue('<section><div data-type="background-block"><p>content</p></div></section>');
    const backgroundBlock = (res[0] as any).children[1];
    expect(backgroundBlock.type).toBe(BACKGROUND_BLOCK_ELEMENT_TYPE);
    expect(backgroundBlock.data).toEqual({ variant: "neutral" });
  });
});
