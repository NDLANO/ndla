/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Meta, StoryObj } from "@storybook/react";
import { NewsletterLink } from "./NewsletterLink";
import { NewsletterLinks } from "./NewsletterLinks";

export default {
  title: "Components/Newsletter Links",
  component: NewsletterLinks,
  tags: ["autodocs"],
  args: {
    title: "Smakebit på våre nyhetsbrev",
    children: [
      <NewsletterLink
        key="1"
        title="Lær KI-triks av en lærer"
        url="https://ndla.no"
        date="2026-10-12"
        description="Det er dere lærere som sitter på de beste erfaringene om bruk av kunstig intelligens i klasserommet."
      />,
      <NewsletterLink
        key="2"
        title="Elevene dine trenger deg!"
        url="https://ndla.no"
        date="2026-09-21"
        description="Kanskje du er den viktigste voksenpersonen elevene dine møter i løpet av skoledagen?"
      />,
    ],
  },
} as Meta<typeof NewsletterLinks>;

export const Default: StoryObj<typeof NewsletterLinks> = {};
