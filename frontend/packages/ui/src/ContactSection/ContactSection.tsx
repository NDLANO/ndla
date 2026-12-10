/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { PageContent, Text } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import type { ComponentPropsWithRef, ReactNode } from "react";
import type { HeadingLevel } from "../types";

export interface ContactSectionProps extends Omit<ComponentPropsWithRef<"section">, "title"> {
  title: ReactNode;
  description?: ReactNode;
  background?: "neutral" | "brand1";
  headingLevel?: HeadingLevel;
  /** Marks the parts that aren't editable text when the section is shown in the editor. */
  inEditor?: boolean;
}

const StyledSection = styled("section", {
  base: {
    fontFamily: "sans",
    paddingBlockStart: "xxlarge",
    paddingBlockEnd: "xxlarge",
    desktop: {
      paddingBlockStart: "3xlarge",
      paddingBlockEnd: "5xlarge",
    },
  },
  variants: {
    background: {
      neutral: {
        background: "background.default",
      },
      brand1: {
        background: "surface.brand.1.subtle",
      },
    },
  },
  defaultVariants: {
    background: "neutral",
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

const CardList = styled("ul", {
  base: {
    listStyle: "none",
    display: "grid",
    gridTemplateColumns: "minmax(0, 1fr)",
    gap: "xxlarge",
    paddingBlockStart: "medium",
    tablet: {
      gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
    },
    desktop: {
      gridTemplateColumns: "repeat(3, minmax(0, 1fr))",
    },
  },
});

export const ContactSection = ({
  title,
  description,
  background,
  headingLevel: InternalHeading = "h2",
  children,
  inEditor,
  ...rest
}: ContactSectionProps) => (
  <StyledSection background={background} data-embed-type="contact-section" data-section="" {...rest}>
    <PageContent variant="page">
      <Header contentEditable={inEditor ? false : undefined}>
        <Text asChild consumeCss textStyle="heading.small">
          <InternalHeading>{title}</InternalHeading>
        </Text>
        {!!description && <Description textStyle="body.large">{description}</Description>}
      </Header>
      <CardList>{children}</CardList>
    </PageContent>
  </StyledSection>
);
