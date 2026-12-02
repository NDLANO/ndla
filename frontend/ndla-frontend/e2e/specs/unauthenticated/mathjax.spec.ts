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
  // Math still renders when the lazy-loaded parts of MathJax (fonts, speech rules) are missing, so check them explicitly
  const failedMathJaxAssets: string[] = [];
  page.on("response", (res) => {
    if (res.url().includes("/assets/mathjax") && res.status() >= 400)
      failedMathJaxAssets.push(`${res.status()} ${res.url()}`);
  });
  page.on("requestfailed", (req) => {
    if (req.url().includes("/assets/mathjax")) failedMathJaxAssets.push(`failed ${req.url()}`);
  });
  const fontLoaded = page.waitForResponse((res) => /\/assets\/mathjax-fonts\/.+\.woff2$/.test(res.url()) && res.ok());
  const speechRulesLoaded = page.waitForResponse(
    (res) => res.url().includes("/assets/mathjax/") && /\/sre\/mathmaps\/.+\.json$/.test(res.url()) && res.ok(),
  );
  await page.goto("/article/8105?disableSSR=true");
  await waitGraphql();
  await expect(page.getByRole("heading", { name: "Andregradslikninger" }).first()).toBeVisible();

  const article = page.locator("article").first();
  // MathJax replaces every raw <math> element with its own CHTML output
  await expect(article.locator("mjx-container[jax='CHTML'] mjx-math").first()).toBeVisible();
  await expect(article.locator("math:not(mjx-container math)")).toHaveCount(0);
  expect(await page.evaluate(() => window.MathJax?.version)).toMatch(/^4\./);
  await fontLoaded;
  await speechRulesLoaded;
  expect(failedMathJaxAssets).toEqual([]);
});
