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
import { CONTACT_CARD_ELEMENT_TYPE, CONTACT_SECTION_ELEMENT_TYPE } from "../types";

const html =
  '<section><ndlaembed data-resource="contact-section" data-title="Key people" data-background="brand1"><ndlaembed data-resource="contact-card" data-name="Ola Nordmann" data-job-title="Leader" data-email="ola@ndla.no" data-image-id="123" data-alt="Portrait"></ndlaembed><ndlaembed data-resource="contact-card" data-name="Kari Nordmann"></ndlaembed></ndlaembed></section>';

const findSection = (value: Descendant[]) =>
  ((value[0] as Element).children as Element[]).find((child) => child.type === CONTACT_SECTION_ELEMENT_TYPE);

describe("contact section serializing", () => {
  test("deserializes the section with its cards", () => {
    const section = findSection(blockContentToEditorValue(html));
    expect(section).toMatchObject({
      type: CONTACT_SECTION_ELEMENT_TYPE,
      data: { resource: "contact-section", title: "Key people", background: "brand1" },
    });
    expect(section?.children).toHaveLength(2);
    expect(section?.children[0]).toMatchObject({
      type: CONTACT_CARD_ELEMENT_TYPE,
      data: { resource: "contact-card", name: "Ola Nordmann", jobTitle: "Leader", email: "ola@ndla.no" },
    });
  });

  test("round trips", () => {
    expect(blockContentToHTML(blockContentToEditorValue(html))).toMatch(html);
  });
});

describe("contact section normalizing", () => {
  const editor = createSlate({ plugins: frontpagePlugins });

  test("wraps a contact card moved out of its contact section in a new one", () => {
    editor.reinitialize({ value: blockContentToEditorValue(html), shouldNormalize: true });
    editor.moveNodes({ at: [0, 1, 0], to: [0, 2] });
    const sections = ((editor.children[0] as Element).children as Element[]).filter(
      (child) => child.type === CONTACT_SECTION_ELEMENT_TYPE,
    );
    expect(sections).toMatchObject([
      { data: { title: "Key people" }, children: [{ data: { name: "Kari Nordmann" } }] },
      {
        data: { resource: "contact-section", title: "Ola Nordmann" },
        children: [
          {
            type: CONTACT_CARD_ELEMENT_TYPE,
            data: { resource: "contact-card", name: "Ola Nordmann", email: "ola@ndla.no", imageId: "123" },
          },
        ],
      },
    ]);
  });

  test("adds a card to an empty contact section", () => {
    editor.reinitialize({
      value: [
        {
          type: SECTION_ELEMENT_TYPE,
          children: [
            { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
            {
              type: CONTACT_SECTION_ELEMENT_TYPE,
              data: { resource: "contact-section", title: "Kontakt" },
              children: [],
            },
            { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
          ],
        },
      ],
      shouldNormalize: true,
    });
    const section = findSection(editor.children);
    expect((section?.children[0] as Element | undefined)?.type).toBe(CONTACT_CARD_ELEMENT_TYPE);
  });
});
