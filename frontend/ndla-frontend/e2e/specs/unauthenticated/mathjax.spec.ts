/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { expect } from "@playwright/test";
import { test } from "../../apiMock";

test("renders mathml with mathjax", async ({ page, waitGraphql }) => {
  await page.goto("/article/8105?disableSSR=true");
  await waitGraphql();
  await expect(page.getByRole("heading", { name: "Andregradslikninger" }).first()).toBeVisible();

  const article = page.locator("article").first();
  // MathJax replaces every raw <math> element with its own CHTML output
  await expect(article.locator("mjx-container[jax='CHTML'] mjx-math").first()).toBeVisible();
  await expect(article.locator("math:not(mjx-container math)")).toHaveCount(0);
  expect(await page.evaluate(() => window.MathJax?.version)).toMatch(/^4\./);
});
