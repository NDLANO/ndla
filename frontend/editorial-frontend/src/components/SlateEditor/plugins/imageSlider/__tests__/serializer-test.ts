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
import { IMAGE_ELEMENT_TYPE } from "../../image/types";
import { IMAGE_SLIDER_ELEMENT_TYPE } from "../types";

const image = (id: string) => ({
  type: IMAGE_ELEMENT_TYPE,
  children: [{ text: "" }],
  data: {
    resource: "image",
    resourceId: id,
    alt: "alt",
    caption: "",
    size: "full",
    align: "",
    url: `https://test/${id}`,
  },
});

const embed = (id: string) =>
  `<ndlaembed data-resource="image" data-resource_id="${id}" data-alt="alt" data-caption="" data-size="full" data-align="" data-url="https://test/${id}"></ndlaembed>`;

const editor: Descendant[] = [
  {
    type: SECTION_ELEMENT_TYPE,
    children: [
      { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
      { type: IMAGE_SLIDER_ELEMENT_TYPE, children: [image("1"), image("2")] },
      { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
    ],
  } as Descendant,
];

const html = `<section><div data-type="image-slider">${embed("1")}${embed("2")}</div></section>`;

describe("image slider serializing tests", () => {
  test("serializing", () => {
    expect(blockContentToHTML(editor)).toEqual(html);
  });

  test("deserializing", () => {
    // The deserializer puts empty paragraphs between all blocks. The image slider normalizer removes them again.
    const paragraph = { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] };
    const deserialized: Descendant[] = [
      {
        type: SECTION_ELEMENT_TYPE,
        children: [
          paragraph,
          { type: IMAGE_SLIDER_ELEMENT_TYPE, children: [paragraph, image("1"), paragraph, image("2"), paragraph] },
          paragraph,
        ],
      } as Descendant,
    ];
    expect(blockContentToEditorValue(html)).toEqual(deserialized);
  });
});
