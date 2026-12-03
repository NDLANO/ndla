/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Heading, PageContent, Text } from "@ndla/primitives";
import type { Meta, StoryFn, StoryObj } from "@storybook/react";
import { ArticleContent, ArticleWrapper } from "../Article/Article";
import { BackgroundBlock } from "./BackgroundBlock";

export default {
  title: "Components/BackgroundBlock",
  component: BackgroundBlock,
  tags: ["autodocs"],
  parameters: {
    inlineStories: true,
    layout: "fullscreen",
  },
  args: {
    variant: "neutral",
  },
  decorators: [
    (Story) => (
      <PageContent variant="article" asChild>
        <ArticleWrapper>
          <ArticleContent>
            <section>
              <p>Innhold før bakgrunnsblokken.</p>
              <Story />
              <p>Innhold etter bakgrunnsblokken.</p>
            </section>
          </ArticleContent>
        </ArticleWrapper>
      </PageContent>
    ),
  ],
} as Meta<typeof BackgroundBlock>;

const Content = () => (
  <>
    <Heading asChild consumeCss textStyle="title.medium">
      <h2>Overskrift</h2>
    </Heading>
    <Text>
      Bakgrunnsfargen strekker seg ut til kanten av skjermen, mens innholdet holder seg innenfor artikkelens bredde.
    </Text>
  </>
);

export const Default: StoryFn<typeof BackgroundBlock> = (args) => (
  <BackgroundBlock {...args}>
    <Content />
  </BackgroundBlock>
);

export const Colored: StoryObj<typeof BackgroundBlock> = {
  args: { variant: "colored" },
  render: (args) => (
    <BackgroundBlock {...args}>
      <Content />
    </BackgroundBlock>
  ),
};

export const WithoutBleed: StoryObj<typeof BackgroundBlock> = {
  args: { variant: "colored", bleed: false },
  render: (args) => (
    <BackgroundBlock {...args}>
      <Content />
    </BackgroundBlock>
  ),
};
