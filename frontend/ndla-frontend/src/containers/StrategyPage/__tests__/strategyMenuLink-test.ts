/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { addStrategyLink } from "../strategyMenuLink";

const menu = [
  { text: "Om NDLA", to: "/om/om-ndla" },
  { text: "Jobb hos oss", to: "/om/jobb-hos-oss" },
  { text: "Nyhetsbrev", to: "/om/nyhetsbrev" },
];

describe("addStrategyLink", () => {
  test("puts the strategy page after Jobb hos oss", () => {
    expect(addStrategyLink(menu, "nb").map((link) => link.to)).toEqual([
      "/om/om-ndla",
      "/om/jobb-hos-oss",
      "/om/strategi-2032",
      "/om/nyhetsbrev",
    ]);
  });

  test("puts it last when the menu has no Jobb hos oss", () => {
    expect(addStrategyLink([menu[0]!], "nb").at(-1)).toEqual({
      text: "Strategi 2032",
      to: "/om/strategi-2032",
    });
  });

  test("uses the page title for the language", () => {
    expect(addStrategyLink([], "en")).toEqual([{ text: "Strategy 2032", to: "/om/strategi-2032" }]);
  });

  test("does not add it twice when the menu already links to it", () => {
    const withStrategy = [...menu, { text: "Strategi 2032", to: "/om/strategi-2032" }];
    expect(addStrategyLink(withStrategy, "nb")).toBe(withStrategy);
  });
});
