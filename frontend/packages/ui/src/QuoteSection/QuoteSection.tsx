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

export interface QuoteSectionProps extends ComponentPropsWithRef<"section"> {
  quote: ReactNode;
  caption?: ReactNode;
}

const StyledSection = styled("section", {
  base: {
    fontFamily: "sans",
    background: "background.default",
    paddingBlockStart: "xxlarge",
    paddingBlockEnd: "xxlarge",
    desktop: {
      paddingBlockEnd: "3xlarge",
    },
  },
});

const StyledFigure = styled("figure", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "large",
    maxWidth: "surface.contentMax",
    marginInline: "auto",
    textAlign: "center",
    "& blockquote": {
      marginBlock: "0",
    },
  },
});

const QuoteIcon = styled("svg", {
  base: {
    flexShrink: "0",
    color: "text.action",
  },
});

const Caption = styled("figcaption", {
  base: {
    display: "flex",
    alignItems: "center",
    gap: "xsmall",
    textStyle: "label.medium",
    fontWeight: "bold",
    color: "text.subtle",
    _before: {
      content: "''",
      width: "large",
      height: "4xsmall",
      flexShrink: "0",
      background: "stroke.default",
      transform: "rotate(-4deg)",
    },
  },
});

export const QuoteSection = ({ quote, caption, ...rest }: QuoteSectionProps) => (
  <StyledSection data-embed-type="quote-section" data-section="" {...rest}>
    <PageContent variant="page">
      <StyledFigure>
        <QuoteIcon width="40" height="32" viewBox="0 0 40 32" fill="none" aria-hidden="true">
          <path
            d="M26.6667 4C25.7826 4 24.9348 4.28095 24.3096 4.78105C23.6845 5.28115 23.3333 5.95942 23.3333 6.66667V14.6667C23.3333 15.3739 23.6845 16.0522 24.3096 16.5523C24.9348 17.0524 25.7826 17.3333 26.6667 17.3333C27.1087 17.3333 27.5326 17.4738 27.8452 17.7239C28.1577 17.9739 28.3333 18.313 28.3333 18.6667V20C28.3333 20.7072 27.9821 21.3855 27.357 21.8856C26.7319 22.3857 25.8841 22.6667 25 22.6667C24.558 22.6667 24.134 22.8071 23.8215 23.0572C23.5089 23.3072 23.3333 23.6464 23.3333 24V26.6667C23.3333 27.0203 23.5089 27.3594 23.8215 27.6095C24.134 27.8595 24.558 28 25 28C27.6522 28 30.1957 27.1571 32.0711 25.6569C33.9464 24.1566 35 22.1217 35 20V6.66667C35 5.95942 34.6488 5.28115 34.0237 4.78105C33.3986 4.28095 32.5507 4 31.6667 4H26.6667ZM8.33333 4C7.44928 4 6.60143 4.28095 5.97631 4.78105C5.35119 5.28115 5 5.95942 5 6.66667V14.6667C5 15.3739 5.35119 16.0522 5.97631 16.5523C6.60143 17.0524 7.44928 17.3333 8.33333 17.3333C8.77536 17.3333 9.19928 17.4738 9.51184 17.7239C9.8244 17.9739 10 18.313 10 18.6667V20C10 20.7072 9.64881 21.3855 9.02369 21.8856C8.39857 22.3857 7.55072 22.6667 6.66667 22.6667C6.22464 22.6667 5.80072 22.8071 5.48816 23.0572C5.17559 23.3072 5 23.6464 5 24V26.6667C5 27.0203 5.17559 27.3594 5.48816 27.6095C5.80072 27.8595 6.22464 28 6.66667 28C9.31883 28 11.8624 27.1571 13.7377 25.6569C15.6131 24.1566 16.6667 22.1217 16.6667 20V6.66667C16.6667 5.95942 16.3155 5.28115 15.6904 4.78105C15.0652 4.28095 14.2174 4 13.3333 4H8.33333Z"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
          />
        </QuoteIcon>
        <Text asChild consumeCss textStyle="title.large" fontWeight="bold">
          <blockquote>{quote}</blockquote>
        </Text>
        {!!caption && <Caption>{caption}</Caption>}
      </StyledFigure>
    </PageContent>
  </StyledSection>
);
