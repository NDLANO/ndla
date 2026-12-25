/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { PARAGRAPH_ELEMENT_TYPE, SECTION_ELEMENT_TYPE } from "@ndla/editor";
import type { Descendant, Element } from "slate";
import { blockContentToEditorValue, blockContentToHTML } from "../../../../../util/articleContentConverter";
import { PAGE_TEASER_ELEMENT_TYPE } from "../types";

describe("page teaser serializing tests", () => {
  const html =
    '<section><ndlaembed data-resource="page-teaser" data-title="Om strategien" data-image-id="123" data-alt="Alt" data-image-side="left" data-background="brand1" data-url="https://ndla.no/om" data-url-text="Les mer"><p>Tekst</p><ul><li>Punkt</li></ul></ndlaembed></section>';

  test("deserializing keeps the data and the rich content", () => {
    const [section] = blockContentToEditorValue(html) as Element[];
    expect(section?.type).toBe(SECTION_ELEMENT_TYPE);
    const teaser = section?.children.find((child) => (child as Element).type === PAGE_TEASER_ELEMENT_TYPE);
    expect(teaser).toMatchObject({
      type: PAGE_TEASER_ELEMENT_TYPE,
      data: {
        resource: "page-teaser",
        title: "Om strategien",
        imageId: "123",
        alt: "Alt",
        imageSide: "left",
        background: "brand1",
        url: "https://ndla.no/om",
        urlText: "Les mer",
      },
    });
    expect((teaser as Element).children.map((child) => (child as Element).type)).toEqual([
      PARAGRAPH_ELEMENT_TYPE,
      "list",
    ]);
  });

  test("serializing round trips", () => {
    expect(blockContentToHTML(blockContentToEditorValue(html))).toMatch(html);
  });

  test("serializing skips teasers that have not been saved yet", () => {
    const editor: Descendant[] = [
      {
        type: SECTION_ELEMENT_TYPE,
        children: [
          { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
          {
            type: PAGE_TEASER_ELEMENT_TYPE,
            isFirstEdit: true,
            children: [{ type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] }],
          },
          { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
        ],
      },
    ];
    expect(blockContentToHTML(editor)).not.toContain("page-teaser");
  });
});
