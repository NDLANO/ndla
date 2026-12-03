/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { createSlate, PARAGRAPH_ELEMENT_TYPE, SECTION_ELEMENT_TYPE } from "@ndla/editor";
import type { Descendant, Element } from "slate";
import { frontpagePlugins } from "../../../../../containers/ArticlePage/FrontpageArticlePage/components/frontpagePlugins";
import { blockContentToEditorValue, blockContentToHTML } from "../../../../../util/articleContentConverter";
import { GOAL_CARD_ELEMENT_TYPE, GOALS_SECTION_ELEMENT_TYPE } from "../types";

const card = (n: number) =>
  `<ndlaembed data-resource="goal-card" data-title="Goal number ${n}" data-label="Goal ${n}" data-image-id="12${n}" data-alt="Alt" data-url="https://ndla.no/om" data-url-text="Les mer"><ul><li>Punkt ${n}</li></ul></ndlaembed>`;

const html = `<section><ndlaembed data-resource="goals-section" data-title="Three goals" data-description="Description">${card(1)}${card(2)}</ndlaembed></section>`;

const findSection = (value: Descendant[]) =>
  ((value[0] as Element).children as Element[]).find((child) => child.type === GOALS_SECTION_ELEMENT_TYPE);

describe("goals section serializing", () => {
  test("deserializes the section with its cards", () => {
    const section = findSection(blockContentToEditorValue(html));
    expect(section).toMatchObject({
      type: GOALS_SECTION_ELEMENT_TYPE,
      data: { resource: "goals-section", title: "Three goals", description: "Description" },
    });
    expect(section?.children).toHaveLength(2);
    expect(section?.children[0]).toMatchObject({
      type: GOAL_CARD_ELEMENT_TYPE,
      data: { resource: "goal-card", title: "Goal number 1", label: "Goal 1", imageId: "121" },
    });
  });

  test("round trips", () => {
    expect(blockContentToHTML(blockContentToEditorValue(html))).toMatch(html);
  });

  test("drops goal cards that have not been saved yet", () => {
    const value: Descendant[] = [
      {
        type: SECTION_ELEMENT_TYPE,
        children: [
          {
            type: GOALS_SECTION_ELEMENT_TYPE,
            data: { resource: "goals-section", title: "Goals" },
            children: [
              {
                type: GOAL_CARD_ELEMENT_TYPE,
                data: { resource: "goal-card", title: "Saved" },
                children: [{ type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "Point" }] }],
              },
              {
                type: GOAL_CARD_ELEMENT_TYPE,
                children: [{ type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "Unsaved" }] }],
              },
            ],
          },
        ],
      },
    ];
    expect(blockContentToHTML(value)).toBe(
      '<section><ndlaembed data-resource="goals-section" data-title="Goals"><ndlaembed data-resource="goal-card" data-title="Saved"><p>Point</p></ndlaembed></ndlaembed></section>',
    );
  });
});

describe("goals section normalizing", () => {
  const editor = createSlate({ plugins: frontpagePlugins });

  test("adds a goal card to an empty section", () => {
    editor.reinitialize({
      value: [
        {
          type: SECTION_ELEMENT_TYPE,
          children: [
            { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
            { type: GOALS_SECTION_ELEMENT_TYPE, data: { resource: "goals-section", title: "Mål" }, children: [] },
            { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
          ],
        },
      ],
      shouldNormalize: true,
    });
    const section = findSection(editor.children);
    expect((section?.children[0] as Element | undefined)?.type).toBe(GOAL_CARD_ELEMENT_TYPE);
  });

  test("wraps a goal card outside a goals section", () => {
    editor.reinitialize({
      value: [
        {
          type: SECTION_ELEMENT_TYPE,
          children: [
            { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
            {
              type: GOAL_CARD_ELEMENT_TYPE,
              data: { resource: "goal-card", title: "Mål" },
              children: [{ type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "Tekst" }] }],
            },
            { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
          ],
        },
      ],
      shouldNormalize: true,
    });
    const section = findSection(editor.children);
    expect((section?.children[0] as Element | undefined)?.type).toBe(GOAL_CARD_ELEMENT_TYPE);
  });

  test("only keeps goal cards inside a goals section", () => {
    editor.reinitialize({
      value: [
        {
          type: SECTION_ELEMENT_TYPE,
          children: [
            { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
            {
              type: GOALS_SECTION_ELEMENT_TYPE,
              data: { resource: "goals-section", title: "Mål" },
              children: [{ type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "Løs tekst" }] }],
            },
            { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
          ],
        },
      ],
      shouldNormalize: true,
    });
    const section = findSection(editor.children);
    expect(section?.children.every((child) => (child as Element).type === GOAL_CARD_ELEMENT_TYPE)).toBe(true);
  });
});
