/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { EmbedMetaData } from "@ndla/types-embed";
import { render, within } from "@testing-library/react";
import { StaticRouter } from "react-router";
import { transform } from "../transform";

const embed = (meta: EmbedMetaData, children = "") => {
  const attrs = Object.entries(meta.embedData)
    .map(([key, value]) => `data-${key.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`)}="${value}"`)
    .join(" ");
  const json = JSON.stringify(meta).replace(/"/g, "&quot;");
  return `<ndlaembed ${attrs} data-json="${json}">${children}</ndlaembed>`;
};

const withImageMeta = ["page-teaser"];

const success = <T extends EmbedMetaData["embedData"]>(embedData: T) =>
  ({
    resource: embedData.resource,
    embedData,
    status: "success",
    data: withImageMeta.includes(embedData.resource) ? {} : undefined,
  }) as EmbedMetaData;

const renderContent = (html: string) =>
  render(
    <StaticRouter location="/om/strategi">
      {transform(`<section>${html}</section>`, { articleLanguage: "nb" })}
    </StaticRouter>,
  );

test("page teasers render rich content, background and link", () => {
  const { container } = renderContent(
    embed(
      success({
        resource: "page-teaser",
        title: "Slik søker du",
        background: "brand1",
        url: "https://ndla.no/om/jobb",
        urlText: "Les mer",
      }),
      "<p>Tekst</p><ul><li><strong>Hvem kan søke?</strong> Alle</li></ul>",
    ),
  );
  const teaser = container.querySelector('[data-embed-type="page-teaser"]') as HTMLElement;
  expect(within(teaser).getByRole("heading", { name: "Slik søker du" })).toBeTruthy();
  expect(within(teaser).getByText("Hvem kan søke?").tagName).toBe("STRONG");
  expect(within(teaser).getByRole("link").getAttribute("href")).toBe("https://ndla.no/om/jobb");

  const withoutText = renderContent(embed(success({ resource: "page-teaser", title: "Uten tekst" }))).container;
  const heading = withoutText.querySelector('[data-embed-type="page-teaser"] h2')!;
  expect(heading.parentElement!.children).toHaveLength(1);
});
