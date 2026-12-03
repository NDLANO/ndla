/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Meta, StoryObj } from "@storybook/react";
import { GoalCard } from "./GoalCard";
import { GoalsSection } from "./GoalsSection";

const image = <img src="https://api.test.ndla.no/image-api/raw/stokkmarknes_004_d013e.jpg" alt="" />;

export default {
  title: "Components/Goals Section",
  component: GoalsSection,
  tags: ["autodocs"],
  args: {
    title: "Tre mål for framtidas læring",
    description:
      "Disse målene skal vi strekke oss etter i videreutviklingen av NDLA som en trygg nasjonal læringsarena og støttespiller for læreren.",
    children: [
      <GoalCard
        key="1"
        image={image}
        label="Mål 1"
        title="NDLA har åpne digitale læremidler som fremmer lærelyst og læring"
        points={[
          "NDLA har innhold av høy kvalitet som følger gjeldende læreplaner",
          "NDLA har et bredt og variert innhold for å nå flest mulig",
          "NDLA har flere modeller for å utvikle og tilby innhold",
        ]}
      />,
      <GoalCard
        key="2"
        image={image}
        label="Mål 2"
        title="NDLA støtter læreren i en kompleks skolehverdag"
        points={[
          "NDLAs innhold og tjenester skaper god pedagogisk bruk av digitale ressurser",
          "NDLA inspirerer lærere til å samarbeide, gjenbruke innhold og utvikle god praksis",
          "NDLA møter lærerne der de er",
          "NDLA bidrar til å utvikle fleksibel opplæring i videregående skole",
        ]}
      />,
      <GoalCard
        key="3"
        image={image}
        label="Mål 3"
        title="NDLA tar en aktiv rolle i å forme framtidas læring"
        points={[
          "NDLA utforsker og tar i bruk ny teknologi gjennom samarbeid med fagmiljø og skole",
          "NDLA bidrar til at lærere og elever bruker KI på måter som styrker læring",
          "NDLAs teknologi og tjenester utvikler læring, og er trygge i bruk",
        ]}
      />,
    ],
  },
} as Meta<typeof GoalsSection>;

export const Default: StoryObj<typeof GoalsSection> = {};
