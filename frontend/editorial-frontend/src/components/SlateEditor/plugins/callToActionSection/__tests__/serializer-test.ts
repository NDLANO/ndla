/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Element } from "slate";
import { blockContentToEditorValue, blockContentToHTML } from "../../../../../util/articleContentConverter";
import { CALL_TO_ACTION_SECTION_ELEMENT_TYPE } from "../types";

describe("call to action section serializing", () => {
  const html =
    '<section><ndlaembed data-resource="call-to-action-section" data-title="Learn more" data-description="Read the foreword" data-icon="download" data-url="https://ndla.no/strategy.pdf" data-url-text="Download"></ndlaembed></section>';

  test("deserializes the data", () => {
    const [section] = blockContentToEditorValue(html) as Element[];
    const block = section?.children.find((child) => (child as Element).type === CALL_TO_ACTION_SECTION_ELEMENT_TYPE);
    expect(block).toMatchObject({
      type: CALL_TO_ACTION_SECTION_ELEMENT_TYPE,
      data: {
        resource: "call-to-action-section",
        title: "Learn more",
        icon: "download",
        url: "https://ndla.no/strategy.pdf",
      },
    });
  });

  test("round trips", () => {
    expect(blockContentToHTML(blockContentToEditorValue(html))).toMatch(html);
  });
});
