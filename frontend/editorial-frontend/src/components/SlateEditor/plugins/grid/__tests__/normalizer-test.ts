/**
 * Copyright (c) 2023-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { createSlate, PARAGRAPH_ELEMENT_TYPE, SECTION_ELEMENT_TYPE } from "@ndla/editor";
import type { Descendant } from "slate";
import { anySlateElementId } from "../../../../../__tests__/vitest.setup";
import { frontpagePlugins } from "../../../../../containers/ArticlePage/FrontpageArticlePage/components/frontpagePlugins";
import { GRID_ELEMENT_TYPE, GRID_CELL_ELEMENT_TYPE } from "../types";

const editor = createSlate({ plugins: frontpagePlugins });

const cell = (text: string) => ({
  type: GRID_CELL_ELEMENT_TYPE,
  data: {},
  children: [{ type: PARAGRAPH_ELEMENT_TYPE, children: [{ text }] }],
});

const expectedCell = (text: string) => ({
  type: GRID_CELL_ELEMENT_TYPE,
  id: anySlateElementId,
  data: {},
  children: [{ type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text }] }],
});

const wrap = (grid: any): Descendant[] => [
  {
    type: SECTION_ELEMENT_TYPE,
    children: [
      { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
      grid,
      { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
    ],
  } as Descendant,
];

const expectedWrap = (grid: any): Descendant[] => [
  {
    type: SECTION_ELEMENT_TYPE,
    id: anySlateElementId,
    children: [
      { type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text: "" }] },
      { ...grid, id: anySlateElementId },
      { type: PARAGRAPH_ELEMENT_TYPE, id: anySlateElementId, children: [{ text: "" }] },
    ],
  } as Descendant,
];

describe("normalizing grid tests", () => {
  test("grid with more cells than columns keeps all cells", () => {
    const editorValue = wrap({
      type: GRID_ELEMENT_TYPE,
      data: { columns: "2" },
      children: [cell("a"), cell("b"), cell("c"), cell("d")],
    });
    const expectedValue = expectedWrap({
      type: GRID_ELEMENT_TYPE,
      data: { columns: "2" },
      children: [expectedCell("a"), expectedCell("b"), expectedCell("c"), expectedCell("d")],
    });

    editor.reinitialize({ value: editorValue, shouldNormalize: true });
    expect(editor.children).toEqual(expectedValue);
  });

  test("grid with fewer cells than columns is left alone", () => {
    const editorValue = wrap({
      type: GRID_ELEMENT_TYPE,
      data: { columns: "4" },
      children: [cell("a"), cell("b")],
    });
    const expectedValue = expectedWrap({
      type: GRID_ELEMENT_TYPE,
      data: { columns: "4" },
      children: [expectedCell("a"), expectedCell("b")],
    });

    editor.reinitialize({ value: editorValue, shouldNormalize: true });
    expect(editor.children).toEqual(expectedValue);
  });

  test("grid without cells gets one empty cell", () => {
    const editorValue = wrap({
      type: GRID_ELEMENT_TYPE,
      data: { columns: "2" },
      children: [],
    });
    const expectedValue = expectedWrap({
      type: GRID_ELEMENT_TYPE,
      data: { columns: "2" },
      children: [expectedCell("")],
    });

    editor.reinitialize({ value: editorValue, shouldNormalize: true });
    expect(editor.children).toEqual(expectedValue);
  });

  test("legacy 2x2 grid is converted to 2 columns", () => {
    const editorValue = wrap({
      type: GRID_ELEMENT_TYPE,
      data: { columns: "2x2" },
      children: [cell("a"), cell("b"), cell("c"), cell("d")],
    });
    const expectedValue = expectedWrap({
      type: GRID_ELEMENT_TYPE,
      data: { columns: "2" },
      children: [expectedCell("a"), expectedCell("b"), expectedCell("c"), expectedCell("d")],
    });

    editor.reinitialize({ value: editorValue, shouldNormalize: true });
    expect(editor.children).toEqual(expectedValue);
  });
});
