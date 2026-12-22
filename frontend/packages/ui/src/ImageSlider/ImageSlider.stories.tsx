/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { PageContent } from "@ndla/primitives";
import type { ImageMetaData } from "@ndla/types-embed";
import type { Meta, StoryObj } from "@storybook/react";
import { ArticleContent, ArticleWrapper } from "../Article/Article";
import { ImageSlider } from "./ImageSlider";

const createEmbed = (
  id: string,
  imageFile: string,
  caption: string,
  dimensions: { width: number; height: number } = { width: 2000, height: 1333 },
): ImageMetaData => ({
  resource: "image",
  status: "success",
  embedData: {
    resource: "image",
    resourceId: id,
    size: "full",
    align: "",
    alt: `Bilde ${id}`,
    caption,
    url: `https://api.test.ndla.no/image-api/v2/images/${id}`,
  },
  data: {
    id,
    inactive: false,
    metaUrl: `https://api.test.ndla.no/image-api/v3/images/${id}`,
    title: { title: `Bilde ${id}`, language: "nb" },
    alttext: { alttext: `Bilde ${id}`, language: "nb" },
    copyright: {
      license: {
        license: "CC-BY-NC-4.0",
        description: "Creative Commons Attribution-NonCommercial 4.0 International",
        url: "https://creativecommons.org/licenses/by-nc/4.0/",
      },
      origin: "https://bilder.ntb.no/r/preview/creative/EXuziiZGWno",
      creators: [{ type: "photographer", name: "Maskot" }],
      processors: [],
      rightsholders: [{ type: "rightsholder", name: "NTB" }],
      processed: false,
    },
    tags: { tags: [], language: "nb" },
    caption: { caption: caption, language: "nb" },
    supportedLanguages: ["nb"],
    created: "2022-01-07T08:26:01Z",
    createdBy: "lA2KgVfhY-fpmgHCYAy5W1DX",
    modelRelease: "yes",
    image: {
      fileName: imageFile,
      size: 1685455,
      contentType: "image/jpeg",
      variants: [],
      imageUrl: `https://api.test.ndla.no/image-api/raw/${imageFile}`,
      dimensions,
      language: "nb",
    },
  },
});

const embeds = [
  createEmbed("61181", "S81WiNgl.jpg", "Bilde 1: Tenåring på skateboardpark. Bildeteksten byttes sammen med bildet."),
  createEmbed(
    "61182",
    "BagNsXHq.jpg",
    "Bilde 2 med en litt lengre bildetekst, for å se at prikkene og knappene ikke flytter seg når teksten blir lengre.",
    { width: 2000, height: 1317 },
  ),
  createEmbed("61183", "IgOjO6og.jpg", "Bilde 3: Bredt bilde.", { width: 1920, height: 804 }),
  createEmbed("61184", "stokkmarknes_004_d013e.jpg", "Bilde 4: Stokkmarknes.", { width: 573, height: 380 }),
  createEmbed("61185", "Ide.jpg", "Bilde 5: Kvadratisk bilde.", { width: 1024, height: 1024 }),
  createEmbed("61186", "NkEZw98N.jpg", "Bilde 6 og siste bilde.", { width: 1405, height: 1405 }),
];

/** Viser to til ti bilder i en serie, med bildetekst og lisens som byttes sammen med bildet. Pilknapper og prikker for navigasjon, og sveip på touch-enheter. Ingen loop og ingen autoplay. */
const meta: Meta<typeof ImageSlider> = {
  title: "Components/ImageSlider",
  component: ImageSlider,
  tags: ["autodocs"],
  args: { embeds },
  decorators: [
    (Story) => (
      <PageContent variant="content" asChild>
        <ArticleWrapper>
          <ArticleContent>
            <Story />
          </ArticleContent>
        </ArticleWrapper>
      </PageContent>
    ),
  ],
};

export default meta;

export const Default: StoryObj<typeof ImageSlider> = {};

export const TwoImages: StoryObj<typeof ImageSlider> = {
  args: { embeds: embeds.slice(0, 2) },
};

export const TenImages: StoryObj<typeof ImageSlider> = {
  args: { embeds: Array.from({ length: 10 }, (_, i) => embeds[i % embeds.length]!) },
};
