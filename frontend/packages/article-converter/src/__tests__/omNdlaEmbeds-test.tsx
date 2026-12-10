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

const withImageMeta = ["page-teaser", "goal-card", "contact-card"];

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

test("goals sections render their goal cards and bullet lists", () => {
  const card = (n: number) =>
    embed(
      success({ resource: "goal-card", title: `Mål nummer ${n}`, label: `Mål ${n}`, url: "/om", urlText: "Les mer" }),
      `<ul><li>Punkt ${n}</li></ul>`,
    );
  const { container } = renderContent(
    embed(
      success({ resource: "goals-section", title: "Tre mål", description: "Beskrivelse" }),
      `\n${card(1)}\n${card(2)}\n`,
    ),
  );

  const section = container.querySelector('[data-embed-type="goals-section"]')!;
  expect(section.hasAttribute("data-section")).toBe(true);
  const cards = section.querySelectorAll('ul > [data-embed-type="goal-card"]');
  expect(cards).toHaveLength(2);
  expect(within(cards[1] as HTMLElement).getByText("Punkt 2")).toBeTruthy();
  expect(
    within(cards[0] as HTMLElement)
      .getByRole("link")
      .getAttribute("href"),
  ).toBe("/om");
  expect(Array.from(section.querySelector("ul")!.childNodes).every((node) => node.nodeType === 1)).toBe(true);
});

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

test("contact cards link the name to the e-mail address when no url is given", () => {
  const { container } = renderContent(
    embed(
      success({ resource: "contact-section", title: "Kontakt", background: "brand1" }),
      embed(success({ resource: "contact-card", name: "Ola Nordmann", jobTitle: "Leder", email: "ola@ndla.no" })),
    ),
  );
  const card = container.querySelector('[data-embed-type="contact-card"]') as HTMLElement;
  expect(within(card).getByRole("link", { name: "Ola Nordmann" }).getAttribute("href")).toBe("mailto:ola@ndla.no");
});

test("newsletter links show a formatted date", () => {
  const { container } = renderContent(
    embed(
      success({ resource: "newsletter-links", title: "Smakebit" }),
      embed(
        success({
          resource: "newsletter-link",
          title: "Lær KI-triks",
          url: "https://pub.dialogapi.no/s/abc",
          date: "2026-10-12",
        }),
      ),
    ),
  );
  const link = container.querySelector('[data-embed-type="newsletter-link"]') as HTMLElement;
  expect(within(link).getByText("12.10.2026").tagName).toBe("TIME");
});

test("quote sections mark the quote language", () => {
  const { container } = renderContent(
    embed(success({ resource: "quote-section", quote: "Eit klart mål", language: "nn", caption: "Strategi" })),
  );
  expect(container.querySelector('blockquote [lang="nn"]')?.textContent).toBe("Eit klart mål");
});

test("call to actions render the link with an icon", () => {
  const { container } = renderContent(
    embed(
      success({
        resource: "call-to-action-section",
        title: "Last ned",
        icon: "download",
        url: "https://ndla.no/strategi.pdf",
        urlText: "Last ned strategien",
      }),
    ),
  );
  const section = container.querySelector('[data-embed-type="call-to-action-section"]') as HTMLElement;
  expect(within(section).getByRole("link", { name: "Last ned strategien" }).getAttribute("href")).toBe(
    "https://ndla.no/strategi.pdf",
  );
});
