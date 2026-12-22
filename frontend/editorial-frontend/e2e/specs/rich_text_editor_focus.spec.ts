/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { expect } from "@playwright/test";
import { test } from "../apiMock";

test.beforeEach(async ({ page }) => {
  await page.goto("/subject-matter/frontpage-article/new");
  await page.getByTestId("slate-editor").click();
  await page.getByTestId("slate-block-picker").click();
  await page.getByTestId("create-campaignBlock").click();
  await expect(page.getByRole("dialog").locator("input[name='link']")).toBeVisible();
});

test("places the caret when tabbing into an empty field", async ({ page }) => {
  const dialog = page.getByRole("dialog");
  const linkText = dialog.locator("div[name='linkText']");

  await dialog.locator("input[name='link']").fill("https://test.test");
  await page.keyboard.press("Tab");

  await expect(linkText).toBeFocused();
  await expect.poll(() => linkText.evaluate((el) => el.contains(window.getSelection()?.anchorNode ?? null))).toBe(true);
  await page.keyboard.type("Les mer");
  await expect(linkText).toHaveText("Les mer");
});

test("keeps the clicked caret position in a field with text", async ({ page }) => {
  const dialog = page.getByRole("dialog");
  const linkText = dialog.locator("div[name='linkText']");

  await linkText.click();
  await page.keyboard.type("Les mer");
  await expect(linkText).toHaveText("Les mer");
  await dialog.locator("input[name='link']").click();

  const text = linkText.getByText("Les mer");
  const { width, height } = (await text.boundingBox())!;
  await text.click({ position: { x: width - 1, y: height / 2 } });
  await page.keyboard.type("!");
  await expect(linkText).toHaveText("Les mer!");
});
