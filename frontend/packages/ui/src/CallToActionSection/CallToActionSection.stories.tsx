/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { DownloadLine } from "@ndla/icons";
import { SafeLinkButton } from "@ndla/safelink";
import type { Meta, StoryObj } from "@storybook/react";
import { CallToActionSection } from "./CallToActionSection";

export default {
  title: "Components/Call To Action Section",
  component: CallToActionSection,
  tags: ["autodocs"],
  args: {
    title: "Vil du lære mer om strategien vår?",
    description:
      "Les representantskapets forord til strategien, og få et bredere innblikk i hvorfor NDLAs samfunnsoppdrag er viktigere enn noen gang.",
    icon: <DownloadLine />,
    children: (
      <SafeLinkButton to="#" variant="link">
        Last ned strategien mot 2032
        <DownloadLine />
      </SafeLinkButton>
    ),
  },
} as Meta<typeof CallToActionSection>;

export const Default: StoryObj<typeof CallToActionSection> = {};

export const WithoutIcon: StoryObj<typeof CallToActionSection> = {
  args: {
    icon: undefined,
  },
};
