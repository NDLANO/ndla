/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { createSlate, PARAGRAPH_ELEMENT_TYPE, SECTION_ELEMENT_TYPE } from "@ndla/editor";
import type { Descendant } from "slate";
import { anySlateElementId } from "../../../../../__tests__/vitest.setup";
import { frontpagePlugins } from "../../../../../containers/ArticlePage/FrontpageArticlePage/components/frontpagePlugins";
import { ASIDE_ELEMENT_TYPE } from "../../aside/asideTypes";
import { FRAMED_CONTENT_ELEMENT_TYPE } from "../../framedContent/framedContentTypes";
import { BACKGROUND_BLOCK_ELEMENT_TYPE } from "../backgroundBlockTypes";

const editor = createSlate({ plugins: frontpagePlugins });

describe("backgroundBlock normalizer tests", () => {
  test("adds paragraphs around and inside empty background block", () => {
    const editorValue: Descendant[] = [
      {
        type: SECTION_ELEMENT_TYPE,
        children: [{ type: BACKGROUND_BLOCK_ELEMENT_TYPE, data: { variant: "neutral" }, children: [] }],
      },
    ];

    const expectedValue: Descendant[] = [
      {
        type: SECTION_ELEMENT_TYPE,
        id: anySlateElementId,
        children: [
          { type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text: "" }] },
          {
            type: BACKGROUND_BLOCK_ELEMENT_TYPE,
            id: anySlateElementId,
            data: { variant: "neutral" },
            children: [{ type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text: "" }] }],
          },
          { type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text: "" }] },
        ],
      },
    ];
    editor.reinitialize({ value: editorValue, shouldNormalize: true });
    expect(editor.children).toEqual(expectedValue);
  });

  test("allows block elements such as aside and framed content as children", () => {
    const editorValue: Descendant[] = [
      {
        type: SECTION_ELEMENT_TYPE,
        children: [
          { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
          {
            type: BACKGROUND_BLOCK_ELEMENT_TYPE,
            data: { variant: "colored" },
            children: [
              { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
              {
                type: ASIDE_ELEMENT_TYPE,
                data: { type: "factAside" },
                children: [{ type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "aside" }] }],
              },
              { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
              {
                type: FRAMED_CONTENT_ELEMENT_TYPE,
                children: [{ type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "framed" }] }],
              },
              { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
            ],
          },
          { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
        ],
      },
    ];

    editor.reinitialize({ value: editorValue, shouldNormalize: true });
    const backgroundBlock = (editor.children[0] as any).children[1];
    expect(backgroundBlock.type).toBe(BACKGROUND_BLOCK_ELEMENT_TYPE);
    expect(backgroundBlock.children.map((c: any) => c.type)).toEqual([
      PARAGRAPH_ELEMENT_TYPE,
      ASIDE_ELEMENT_TYPE,
      PARAGRAPH_ELEMENT_TYPE,
      FRAMED_CONTENT_ELEMENT_TYPE,
      PARAGRAPH_ELEMENT_TYPE,
    ]);
  });

  test("unwraps nested background blocks", () => {
    const editorValue: Descendant[] = [
      {
        type: SECTION_ELEMENT_TYPE,
        children: [
          { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
          {
            type: BACKGROUND_BLOCK_ELEMENT_TYPE,
            data: { variant: "neutral" },
            children: [
              {
                type: BACKGROUND_BLOCK_ELEMENT_TYPE,
                data: { variant: "colored" },
                children: [{ type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "nested" }] }],
              },
            ],
          },
          { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
        ],
      },
    ];

    const expectedValue: Descendant[] = [
      {
        type: SECTION_ELEMENT_TYPE,
        id: anySlateElementId,
        children: [
          { type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text: "" }] },
          {
            type: BACKGROUND_BLOCK_ELEMENT_TYPE,
            id: anySlateElementId,
            data: { variant: "neutral" },
            children: [
              { type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text: "" }] },
              { type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text: "nested" }] },
            ],
          },
          { type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text: "" }] },
        ],
      },
    ];
    editor.reinitialize({ value: editorValue, shouldNormalize: true });
    expect(editor.children).toEqual(expectedValue);
  });

  test("unwraps background block placed inside framed content", () => {
    const editorValue: Descendant[] = [
      {
        type: SECTION_ELEMENT_TYPE,
        children: [
          { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
          {
            type: FRAMED_CONTENT_ELEMENT_TYPE,
            children: [
              { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
              {
                type: BACKGROUND_BLOCK_ELEMENT_TYPE,
                data: { variant: "neutral" },
                children: [{ type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "inner" }] }],
              },
              { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
            ],
          },
          { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
        ],
      },
    ];

    editor.reinitialize({ value: editorValue, shouldNormalize: true });
    const framed = (editor.children[0] as any).children[1];
    expect(framed.type).toBe(FRAMED_CONTENT_ELEMENT_TYPE);
    expect(framed.children.some((c: any) => c.type === BACKGROUND_BLOCK_ELEMENT_TYPE)).toBe(false);
  });
});
