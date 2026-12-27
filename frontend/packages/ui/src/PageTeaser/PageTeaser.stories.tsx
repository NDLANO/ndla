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
    children: (
      <p>
        NDLAs strategi tar utgangspunkt i vårt samfunnsoppdrag og gir klare og tydelige mål for hvordan vi skal løse
        dette i årene som kommer.
      </p>
    ),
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

export const WithBackground: StoryObj<typeof PageTeaser> = {
  args: {
    title: "Hva gjør vi?",
    imageSide: "left",
    background: "brand1",
    link: {
      url: "#",
      text: "Les mer om hva vi gjør",
    },
  },
};

export const WithList: StoryObj<typeof PageTeaser> = {
  args: {
    title: "Slik søker du jobb hos oss",
    children: (
      <>
        <p>Her er noen viktige punkter du bør lese gjennom før du søker jobb hos oss:</p>
        <ul>
          <li>
            <strong>Hvem kan søke?</strong> Du må være ansatt i en av landets fylkeskommuner.
          </li>
          <li>
            <strong>Søknadsprosess:</strong> Send en skriftlig søknad og CV til stilling@ndla.no.
          </li>
        </ul>
      </>
    ),
  },
};

export const WithoutImage: StoryObj<typeof PageTeaser> = {
  args: {
    image: undefined,
  },
};
