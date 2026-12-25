/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { KeyboardEvent } from "react";
import type { Descendant, Point } from "slate";
import { createSlate } from "../../../editor/createSlate";
import { paragraphPlugin } from "../../paragraph/paragraphPlugin";
import { PARAGRAPH_ELEMENT_TYPE } from "../../paragraph/paragraphTypes";
import { sectionPlugin } from "../../section/sectionPlugin";
import { SECTION_ELEMENT_TYPE } from "../../section/sectionTypes";
import { spanPlugin } from "../../span/spanPlugin";
import { SPAN_ELEMENT_TYPE } from "../../span/spanTypes";
import { listPlugin } from "../listPlugin";
import { LIST_ELEMENT_TYPE, LIST_ITEM_ELEMENT_TYPE } from "../listTypes";

const paragraph = (children: Descendant[]): Descendant => ({ type: PARAGRAPH_ELEMENT_TYPE, children });

const list = (children: Descendant[]): Descendant => ({
  type: LIST_ELEMENT_TYPE,
  listType: "bulleted-list",
  data: {},
  children: [{ type: LIST_ITEM_ELEMENT_TYPE, children: [paragraph(children)] }],
});

const span = (text: string): Descendant => ({ type: SPAN_ELEMENT_TYPE, data: {}, children: [{ text }] });

const section = (child: Descendant): Descendant => ({
  type: SECTION_ELEMENT_TYPE,
  children: [paragraph([{ text: "" }]), child, paragraph([{ text: "" }])],
});

const pressBackspace = (children: Descendant[], point: Point) => {
  const editor = createSlate({ plugins: [sectionPlugin, listPlugin, paragraphPlugin, spanPlugin] });
  editor.reinitialize({ value: [section(list(children))], shouldNormalize: true });
  editor.select(point);
  let defaultPrevented = false;
  const event = {
    key: "Backspace",
    which: 8,
    preventDefault: () => {
      defaultPrevented = true;
    },
  } as unknown as KeyboardEvent<HTMLDivElement>;
  editor.onKeyDown(event);
  if (!defaultPrevented) editor.deleteBackward("character");
  return editor.children;
};

describe("backspace in a list item", () => {
  test("lifts the list item when the cursor is at the start", () => {
    const children = pressBackspace([{ text: "abc" }], { path: [0, 1, 0, 0, 0], offset: 0 });
    expect(children).toEqual([section(paragraph([{ text: "abc" }]))]);
  });

  test.each([
    ["the only character", "a", ""],
    ["the first character", "abc", "bc"],
  ])("deletes %s", (_, before, after) => {
    const children = pressBackspace([{ text: before }], { path: [0, 1, 0, 0, 0], offset: 1 });
    expect(children).toEqual([section(list([{ text: after }]))]);
  });

  test("lifts the list item when the cursor is at the start of a leading inline element", () => {
    const content = [{ text: "" }, span("abc"), { text: "" }];
    const children = pressBackspace(content, { path: [0, 1, 0, 0, 1, 0], offset: 0 });
    expect(children).toEqual([section(paragraph(content))]);
  });
});
