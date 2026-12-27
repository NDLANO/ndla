/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ArrowRightLine } from "@ndla/icons";
import { PageContent, Text } from "@ndla/primitives";
import { SafeLinkButton } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import { Children, type ComponentPropsWithRef, type ReactNode } from "react";
import type { HeadingLevel } from "../types";

export interface PageTeaserProps extends Omit<ComponentPropsWithRef<"section">, "title"> {
  title: ReactNode;
  children?: ReactNode;
  image?: ReactNode;
  imageSide?: "left" | "right";
  background?: "neutral" | "brand1";
  link?: {
    url: string;
    text: ReactNode;
  };
  headingLevel?: HeadingLevel;
  /** Marks the parts that aren't editable text when the teaser is shown in the editor. */
  inEditor?: boolean;
}

const StyledSection = styled("section", {
  base: {
    fontFamily: "sans",
    paddingBlock: "xxlarge",
    desktop: {
      paddingBlock: "3xlarge",
    },
  },
  variants: {
    background: {
      neutral: {
        background: "background.default",
      },
      brand1: {
        background: "surface.brand.1.moderate",
      },
    },
  },
  defaultVariants: {
    background: "neutral",
  },
});

const Wrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xxlarge",
    desktop: {
      flexDirection: "row",
      alignItems: "center",
    },
  },
  variants: {
    imageSide: {
      left: {
        desktop: {
          flexDirection: "row-reverse",
        },
      },
      right: {},
    },
  },
});

const Content = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "flex-start",
    gap: "medium",
    desktop: {
      flex: "1",
      minWidth: "0",
    },
  },
});

const Description = styled("div", {
  base: {
    alignSelf: "stretch",
    display: "flex",
    flexDirection: "column",
    gap: "xsmall",
    textStyle: "body.large",
    "& :is(p, ul, ol)": {
      marginBlock: "0",
    },
  },
});

const ImageWrapper = styled("div", {
  base: {
    width: "full",
    aspectRatio: "3/2",
    overflow: "hidden",
    desktop: {
      flex: "1",
      minWidth: "0",
    },
    "& img": {
      width: "full",
      height: "full",
      objectFit: "cover",
    },
  },
});

const StyledSafeLinkButton = styled(SafeLinkButton, {
  base: {
    color: "text.default",
    textStyle: "body.medium",
  },
});

export const PageTeaser = ({
  title,
  children,
  image,
  imageSide = "right",
  background,
  link,
  headingLevel: InternalHeading = "h2",
  inEditor,
  ...rest
}: PageTeaserProps) => (
  <StyledSection background={background} data-embed-type="page-teaser" data-section="" {...rest}>
    <PageContent variant="page">
      <Wrapper imageSide={imageSide}>
        <Content>
          <Text asChild consumeCss textStyle="heading.small">
            <InternalHeading contentEditable={inEditor ? false : undefined}>{title}</InternalHeading>
          </Text>
          {Children.toArray(children).length > 0 && <Description>{children}</Description>}
          {!!link?.url && (
            <StyledSafeLinkButton to={link.url} variant="link" contentEditable={inEditor ? false : undefined}>
              {link.text}
              <ArrowRightLine />
            </StyledSafeLinkButton>
          )}
        </Content>
        {!!image && <ImageWrapper contentEditable={inEditor ? false : undefined}>{image}</ImageWrapper>}
      </Wrapper>
    </PageContent>
  </StyledSection>
);
