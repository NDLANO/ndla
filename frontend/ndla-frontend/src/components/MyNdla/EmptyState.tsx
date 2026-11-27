/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Text } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import type { ReactNode } from "react";

const EmptyStateRoot = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "large",
    width: "full",
    paddingBlock: "xxlarge",
    paddingInline: "medium",
    background: "surface.default",
    boxShadow: "xsmall",
    textAlign: "center",
  },
});

const IllustrationWrapper = styled("div", {
  base: {
    display: "flex",
    justifyContent: "center",
    width: "full",
  },
});

const TextWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xxsmall",
  },
});

interface Props {
  illustration: ReactNode;
  title: string;
  description: string;
}

export const EmptyState = ({ illustration, title, description }: Props) => (
  <EmptyStateRoot>
    <IllustrationWrapper aria-hidden>{illustration}</IllustrationWrapper>
    <TextWrapper>
      <Text textStyle="title.small">{title}</Text>
      <Text textStyle="body.small" color="text.subtle">
        {description}
      </Text>
    </TextWrapper>
  </EmptyStateRoot>
);
