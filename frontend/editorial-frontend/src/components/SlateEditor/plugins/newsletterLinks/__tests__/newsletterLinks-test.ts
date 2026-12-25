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
import { NEWSLETTER_LINK_ELEMENT_TYPE, NEWSLETTER_LINKS_ELEMENT_TYPE } from "../types";

const html =
  '<section><ndlaembed data-resource="newsletter-links" data-title="Newsletters"><ndlaembed data-resource="newsletter-link" data-title="AI tricks" data-url="https://pub.dialogapi.no/s/abc" data-date="2026-10-12" data-description="Intro"></ndlaembed></ndlaembed></section>';

const findSection = (value: Descendant[]) =>
  ((value[0] as Element).children as Element[]).find((child) => child.type === NEWSLETTER_LINKS_ELEMENT_TYPE);

describe("newsletter links", () => {
  test("deserializes the links", () => {
    const section = findSection(blockContentToEditorValue(html));
    expect(section?.children[0]).toMatchObject({
      type: NEWSLETTER_LINK_ELEMENT_TYPE,
      data: { resource: "newsletter-link", title: "AI tricks", date: "2026-10-12" },
    });
  });

  test("round trips", () => {
    expect(blockContentToHTML(blockContentToEditorValue(html))).toMatch(html);
  });

  test("wraps a newsletter link outside a newsletter links section", () => {
    const editor = createSlate({ plugins: frontpagePlugins });
    editor.reinitialize({
      value: [
        {
          type: SECTION_ELEMENT_TYPE,
          children: [
            { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
            {
              type: NEWSLETTER_LINK_ELEMENT_TYPE,
              data: { resource: "newsletter-link", title: "AI tricks", url: "https://ndla.no" },
              children: [{ text: "" }],
            },
            { type: PARAGRAPH_ELEMENT_TYPE, children: [{ text: "" }] },
          ],
        },
      ],
      shouldNormalize: true,
    });
    const section = findSection(editor.children);
    expect((section?.children[0] as Element | undefined)?.type).toBe(NEWSLETTER_LINK_ELEMENT_TYPE);
  });
});
