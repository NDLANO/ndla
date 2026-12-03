/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Meta, StoryObj } from "@storybook/react";
import { PageTeaser } from "./PageTeaser";

export default {
  title: "Components/Page Teaser",
  component: PageTeaser,
  tags: ["autodocs"],
  args: {
    title: "Om strategien",
    description:
      "NDLAs strategi tar utgangspunkt i vårt samfunnsoppdrag og gir klare og tydelige mål for hvordan vi skal løse dette i årene som kommer.",
    image: <img src="https://api.test.ndla.no/image-api/raw/stokkmarknes_004_d013e.jpg" alt="" />,
  },
} as Meta<typeof PageTeaser>;

export const Default: StoryObj<typeof PageTeaser> = {};

export const ImageLeft: StoryObj<typeof PageTeaser> = {
  args: {
    imageSide: "left",
  },
};

export const WithLink: StoryObj<typeof PageTeaser> = {
  args: {
    title: "Hvem er vi?",
    link: {
      url: "#",
      text: "Les mer om hvem vi er",
    },
  },
};

export const WithoutImage: StoryObj<typeof PageTeaser> = {
  args: {
    image: undefined,
  },
};
