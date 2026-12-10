/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ExternalLinkLine } from "@ndla/icons";
import { Text } from "@ndla/primitives";
import { SafeLink } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import { toIntlLanguage } from "@ndla/util";
import { type ComponentPropsWithRef, type ReactNode, useMemo } from "react";
import { useTranslation } from "react-i18next";
import type { HeadingLevel } from "../types";

export interface NewsletterLinkProps extends Omit<ComponentPropsWithRef<"li">, "title"> {
  title: ReactNode;
  url: string;
  date?: string;
  description?: ReactNode;
  language?: string;
  headingLevel?: HeadingLevel;
}

const StyledSafeLink = styled(SafeLink, {
  base: {
    display: "flex",
    alignItems: "center",
    gap: "medium",
    paddingBlock: "medium",
    borderBlockEnd: "1px solid",
    borderColor: "stroke.discrete",
    color: "text.default",
    textDecoration: "none",
    "& [data-title]": {
      textDecoration: "none",
    },
    _hover: {
      "& [data-title]": {
        textDecoration: "underline",
      },
    },
    _focusVisible: {
      "& [data-title]": {
        textDecoration: "underline",
      },
    },
    "& > svg": {
      flexShrink: "0",
      width: "large",
      height: "large",
    },
  },
});

const DateBadge = styled(Text, {
  base: {
    flexShrink: "0",
    alignSelf: "stretch",
    display: "flex",
    alignItems: "center",
    background: "surface.brand.1.subtle",
    borderRadius: "small",
    paddingBlock: "xxsmall",
    paddingInline: "xsmall",
    tabletDown: {
      display: "none",
    },
  },
});

const Content = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xxsmall",
    flex: "1",
  },
});

export const NewsletterLink = ({
  title,
  url,
  date,
  description,
  language,
  headingLevel: InternalHeading = "h3",
  children,
  ...rest
}: NewsletterLinkProps) => {
  const { i18n } = useTranslation();
  const formattedDate = useMemo(() => {
    if (!date) return undefined;
    const parsed = new Date(date);
    if (Number.isNaN(parsed.getTime())) return undefined;
    return new Intl.DateTimeFormat(toIntlLanguage(language ?? i18n.language), {
      timeZone: "Europe/Oslo",
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
    }).format(parsed);
  }, [date, language, i18n.language]);

  return (
    <li data-embed-type="newsletter-link" {...rest}>
      <StyledSafeLink to={url}>
        {!!formattedDate && (
          <DateBadge asChild consumeCss textStyle="body.medium">
            <time dateTime={date}>{formattedDate}</time>
          </DateBadge>
        )}
        <Content>
          <Text asChild consumeCss textStyle="label.large" fontWeight="bold">
            <InternalHeading data-title="">{title}</InternalHeading>
          </Text>
          {!!description && <Text textStyle="body.large">{description}</Text>}
        </Content>
        <ExternalLinkLine aria-hidden />
      </StyledSafeLink>
      {children}
    </li>
  );
};
