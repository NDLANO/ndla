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
import type { ReactNode } from "react";
import type { HeadingLevel } from "../types";

export interface PageTeaserProps {
  title: ReactNode;
  description: ReactNode;
  image?: ReactNode;
  imageSide?: "left" | "right";
  link?: {
    url: string;
    text: ReactNode;
  };
  headingLevel?: HeadingLevel;
  className?: string;
}

const StyledSection = styled("section", {
  base: {
    background: "background.default",
    paddingBlock: "xxlarge",
    desktop: {
      paddingBlock: "3xlarge",
    },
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
  },
});

export const PageTeaser = ({
  title,
  description,
  image,
  imageSide = "right",
  link,
  headingLevel: InternalHeading = "h2",
  className,
}: PageTeaserProps) => (
  <StyledSection className={className} data-embed-type="page-teaser">
    <PageContent variant="page">
      <Wrapper imageSide={imageSide}>
        <Content>
          <Text asChild consumeCss textStyle="heading.small">
            <InternalHeading>{title}</InternalHeading>
          </Text>
          <Text textStyle="body.large">{description}</Text>
          {!!link?.url && (
            <StyledSafeLinkButton to={link.url} variant="link">
              {link.text}
              <ArrowRightLine />
            </StyledSafeLinkButton>
          )}
        </Content>
        {!!image && <ImageWrapper>{image}</ImageWrapper>}
      </Wrapper>
    </PageContent>
  </StyledSection>
);
