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
import { IMAGE_ELEMENT_TYPE } from "../../image/types";
import { IMAGE_SLIDER_ELEMENT_TYPE } from "../types";

const editor = createSlate({ plugins: frontpagePlugins });

const image = (id: string) => ({
  type: IMAGE_ELEMENT_TYPE,
  data: { resource: "image", resourceId: id },
  children: [{ text: "" }],
});

const expectedImage = (id: string) => ({ ...image(id), id: anySlateElementId });

const wrap = (slider: any): Descendant[] => [
  {
    type: SECTION_ELEMENT_TYPE,
    children: [
      { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
      slider,
      { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
    ],
  } as Descendant,
];

const expectedWrap = (slider: any): Descendant[] => [
  {
    type: SECTION_ELEMENT_TYPE,
    id: anySlateElementId,
    children: [
      { type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text: "" }] },
      { ...slider, id: anySlateElementId },
      { type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text: "" }] },
    ],
  } as Descendant,
];

describe("normalizing image slider tests", () => {
  test("images next to each other are left alone", () => {
    const value = wrap({ type: IMAGE_SLIDER_ELEMENT_TYPE, children: [image("1"), image("2"), image("3")] });
    const expected = expectedWrap({
      type: IMAGE_SLIDER_ELEMENT_TYPE,
      children: [expectedImage("1"), expectedImage("2"), expectedImage("3")],
    });

    editor.reinitialize({ value, shouldNormalize: true });
    expect(editor.children).toEqual(expected);
  });

  test("removes children that are not images", () => {
    const value = wrap({
      type: IMAGE_SLIDER_ELEMENT_TYPE,
      children: [image("1"), { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "text" }] }, image("2")],
    });
    const expected = expectedWrap({
      type: IMAGE_SLIDER_ELEMENT_TYPE,
      children: [expectedImage("1"), expectedImage("2")],
    });

    editor.reinitialize({ value, shouldNormalize: true });
    expect(editor.children).toEqual(expected);
  });

  test("an empty slider is kept", () => {
    const value = wrap({ type: IMAGE_SLIDER_ELEMENT_TYPE, children: [{ text: "" }] });
    const expected = expectedWrap({ type: IMAGE_SLIDER_ELEMENT_TYPE, children: [{ text: "" }] });

    editor.reinitialize({ value, shouldNormalize: true });
    expect(editor.children).toEqual(expected);
  });

  test("adds paragraphs around the slider", () => {
    const value: Descendant[] = [
      {
        type: SECTION_ELEMENT_TYPE,
        children: [{ type: IMAGE_SLIDER_ELEMENT_TYPE, children: [image("1"), image("2")] }],
      } as Descendant,
    ];
    const expected = expectedWrap({
      type: IMAGE_SLIDER_ELEMENT_TYPE,
      children: [expectedImage("1"), expectedImage("2")],
    });

    editor.reinitialize({ value, shouldNormalize: true });
    expect(editor.children).toEqual(expected);
  });
});
