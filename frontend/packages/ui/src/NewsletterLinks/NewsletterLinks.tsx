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

export interface NewsletterLinksProps extends Omit<ComponentPropsWithRef<"section">, "title"> {
  title: ReactNode;
  headingLevel?: HeadingLevel;
  /** Marks the parts that aren't editable text when the section is shown in the editor. */
  inEditor?: boolean;
}

const StyledSection = styled("section", {
  base: {
    fontFamily: "sans",
    background: "background.default",
    paddingBlockStart: "xxlarge",
    paddingBlockEnd: "xxlarge",
    desktop: {
      paddingBlockEnd: "5xlarge",
    },
  },
});

const Wrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "medium",
  },
});

const LinkList = styled("ul", {
  base: {
    listStyle: "none",
    display: "flex",
    flexDirection: "column",
  },
});

export const NewsletterLinks = ({
  title,
  headingLevel: InternalHeading = "h2",
  children,
  inEditor,
  ...rest
}: NewsletterLinksProps) => (
  <StyledSection data-embed-type="newsletter-links" data-section="" {...rest}>
    <PageContent variant="page">
      <Wrapper>
        <Text asChild consumeCss textStyle="heading.small">
          <InternalHeading contentEditable={inEditor ? false : undefined}>{title}</InternalHeading>
        </Text>
        <LinkList>{children}</LinkList>
      </Wrapper>
    </PageContent>
  </StyledSection>
);
