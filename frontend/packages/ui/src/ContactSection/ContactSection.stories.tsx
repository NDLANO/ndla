/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Meta, StoryObj } from "@storybook/react";
import { ContactCard } from "./ContactCard";
import { ContactSection } from "./ContactSection";

const image = <img src="https://api.test.ndla.no/image-api/raw/stokkmarknes_004_d013e.jpg" alt="" />;

export default {
  title: "Components/Contact Section",
  component: ContactSection,
  tags: ["autodocs"],
  args: {
    title: "Våre nøkkelpersoner",
    description:
      "Har du generelle spørsmål om NDLA, pressespørsmål, eller ønsker du å bestille besøk fra oss? Ta kontakt!",
    children: [
      <ContactCard
        key="1"
        image={image}
        name="Ola Nordmann"
        jobTitle="Daglig leder og ansvarlig redaktør"
        email="ola@ndla.no"
        description="Ta kontakt ved overordnede henvendelser samt ved spørsmål knyttet til strategiske samarbeid."
      />,
      <ContactCard
        key="2"
        image={image}
        name="Kari Nordmann"
        jobTitle="Leder for kommunikasjon og marked"
        email="kari@ndla.no"
        description="Ta kontakt ved mediehenvendelser, forespørsler om foredrag, skolebesøk og arrangementer."
      />,
      <ContactCard
        key="3"
        image={image}
        name="Per Nordmann"
        jobTitle="Pedagogisk leder"
        email="per@ndla.no"
        description="Ta kontakt om kvalitet, utvikling og didaktisk bruk av ndla.no."
      />,
    ],
  },
} as Meta<typeof ContactSection>;

export const KeyPeople: StoryObj<typeof ContactSection> = {};

export const Team: StoryObj<typeof ContactSection> = {
  args: {
    title: "Våre fagredaktører",
    background: "brand1",
    children: [
      <ContactCard key="1" image={image} name="Ola Nordmann" jobTitle="Fagredaktør for IT og medieproduksjon" />,
      <ContactCard key="2" image={image} name="Kari Nordmann" jobTitle="Fagredaktør for naturfag" />,
      <ContactCard key="3" image={image} name="Per Nordmann" jobTitle="Fagredaktør for norsk" />,
      <ContactCard key="4" image={image} name="Lise Nordmann" jobTitle="Fagredaktør for samfunnsfag" />,
    ],
  },
};
