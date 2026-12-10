/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Text } from "@ndla/primitives";
import { SafeLink } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import type { ComponentPropsWithRef, ReactNode } from "react";
import { useTranslation } from "react-i18next";
import type { HeadingLevel } from "../types";

export interface ContactCardProps extends ComponentPropsWithRef<"li"> {
  name: ReactNode;
  jobTitle?: ReactNode;
  email?: string;
  description?: ReactNode;
  url?: string;
  image?: ReactNode;
  headingLevel?: HeadingLevel;
}

const StyledListItem = styled("li", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "medium",
  },
});

const ImageWrapper = styled("div", {
  base: {
    aspectRatio: "4/5",
    overflow: "hidden",
    "& img": {
      width: "full",
      height: "full",
      objectFit: "cover",
    },
  },
});

const Details = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xxsmall",
  },
});

const NameLink = styled(SafeLink, {
  base: {
    color: "text.strong",
    textDecoration: "underline",
    _hover: {
      textDecoration: "none",
    },
    _focusVisible: {
      textDecoration: "none",
    },
  },
});

const EmailLink = styled("a", {
  base: {
    color: "text.subtle",
    textDecoration: "underline",
    _hover: {
      textDecoration: "none",
    },
  },
});

export const ContactCard = ({
  name,
  jobTitle,
  email,
  description,
  url,
  image,
  headingLevel: InternalHeading = "h3",
  children,
  ...rest
}: ContactCardProps) => {
  const { t } = useTranslation();
  const nameLink = url ?? (email ? `mailto:${email}` : undefined);

  return (
    <StyledListItem data-embed-type="contact-card" {...rest}>
      {!!image && <ImageWrapper>{image}</ImageWrapper>}
      <Details>
        <Text asChild consumeCss textStyle="label.large" fontWeight="bold" color="text.strong">
          <InternalHeading>{nameLink ? <NameLink to={nameLink}>{name}</NameLink> : name}</InternalHeading>
        </Text>
        {!!jobTitle && (
          <Text textStyle="body.medium" color="text.subtle">
            {jobTitle}
          </Text>
        )}
        {!!email && (
          <Text textStyle="body.medium" color="text.subtle">
            {`${t("email")}: `}
            <EmailLink href={`mailto:${email}`}>{email}</EmailLink>
          </Text>
        )}
      </Details>
      {!!description && (
        <Text textStyle="body.medium" color="text.subtle">
          {description}
        </Text>
      )}
      {children}
    </StyledListItem>
  );
};
