/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { PageContent, Text } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import type { ReactNode } from "react";
import type { HeadingLevel } from "../types";

export interface GoalsSectionProps {
  title: ReactNode;
  description?: ReactNode;
  headingLevel?: HeadingLevel;
  children: ReactNode;
  className?: string;
}

const StyledSection = styled("section", {
  base: {
    background: "surface.brand.1.subtle",
    paddingBlock: "xxlarge",
    desktop: {
      paddingBlock: "3xlarge",
    },
  },
});

const Header = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "small",
    paddingBlockEnd: "medium",
  },
});

const Description = styled(Text, {
  base: {
    maxWidth: "surface.contentMax",
  },
});

const GoalList = styled("ul", {
  base: {
    listStyle: "none",
    display: "grid",
    gridTemplateColumns: "minmax(0, 1fr)",
    gap: "small",
    paddingBlockStart: "medium",
    tablet: {
      gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
    },
    tabletToDesktop: {
      "& > li:last-child:nth-child(odd)": {
        gridColumn: "span 2",
      },
    },
    desktop: {
      gridTemplateColumns: "repeat(3, minmax(0, 1fr))",
    },
  },
});

export const GoalsSection = ({
  title,
  description,
  headingLevel: InternalHeading = "h2",
  children,
  className,
}: GoalsSectionProps) => (
  <StyledSection className={className} data-embed-type="goals-section">
    <PageContent variant="page">
      <Header>
        <Text asChild consumeCss textStyle="heading.small">
          <InternalHeading>{title}</InternalHeading>
        </Text>
        {!!description && <Description textStyle="body.large">{description}</Description>}
      </Header>
      <GoalList>{children}</GoalList>
    </PageContent>
  </StyledSection>
);
