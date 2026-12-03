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

export interface CallToActionSectionProps extends Omit<ComponentPropsWithRef<"section">, "title"> {
  title: ReactNode;
  description?: ReactNode;
  icon?: ReactNode;
  headingLevel?: HeadingLevel;
  children?: ReactNode;
}

const StyledSection = styled("section", {
  base: {
    fontFamily: "sans",
    "--slant": "spacing.large",
    background: "surface.brand.2.moderate",
    clipPath: "polygon(0 var(--slant), 100% 0, 100% 100%, 0 100%)",
    paddingBlockStart: "[calc(var(--slant) + token(spacing.xxlarge))]",
    paddingBlockEnd: "xxlarge",
    tablet: {
      "--slant": "spacing.xxlarge",
    },
    desktop: {
      "--slant": "spacing.4xlarge",
      paddingBlockStart: "[calc(var(--slant) + token(spacing.3xlarge))]",
      paddingBlockEnd: "4xlarge",
    },
  },
});

const Wrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "flex-start",
    gap: "medium",
    tablet: {
      flexDirection: "row",
      alignItems: "center",
      gap: "xxlarge",
    },
  },
});

const IconWrapper = styled("div", {
  base: {
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    flexShrink: "0",
    padding: "medium",
    borderRadius: "full",
    background: "surface.brand.2.subtle",
    "& svg": {
      width: "xxlarge",
      height: "xxlarge",
    },
  },
});

const Content = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "flex-start",
    gap: "medium",
    flex: "1",
  },
});

const TextWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "small",
  },
});

export const CallToActionSection = ({
  title,
  description,
  icon,
  headingLevel: InternalHeading = "h2",
  children,
  ...rest
}: CallToActionSectionProps) => (
  <StyledSection data-embed-type="call-to-action-section" data-section="" {...rest}>
    <PageContent variant="page">
      <Wrapper>
        {!!icon && <IconWrapper aria-hidden="true">{icon}</IconWrapper>}
        <Content>
          <TextWrapper>
            <Text asChild consumeCss textStyle="heading.small">
              <InternalHeading>{title}</InternalHeading>
            </Text>
            {!!description && <Text textStyle="body.large">{description}</Text>}
          </TextWrapper>
          {children}
        </Content>
      </Wrapper>
    </PageContent>
  </StyledSection>
);
