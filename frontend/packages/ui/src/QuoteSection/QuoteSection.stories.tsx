/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Meta, StoryObj } from "@storybook/react";
import { QuoteSection } from "./QuoteSection";

export default {
  title: "Components/Quote Section",
  component: QuoteSection,
  tags: ["autodocs"],
  args: {
    quote:
      "Eit klart mål: å vidareutvikle NDLA som ein trygg nasjonal læringsarena og vere den beste støttespelaren for læraren",
    caption: "NDLA strategi mot 2032",
  },
} as Meta<typeof QuoteSection>;

export const Default: StoryObj<typeof QuoteSection> = {};

export const WithoutCaption: StoryObj<typeof QuoteSection> = {
  args: {
    caption: undefined,
  },
};
