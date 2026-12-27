/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ArrowRightLine } from "@ndla/icons";
import { Text } from "@ndla/primitives";
import { SafeLinkButton } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import type { ComponentPropsWithRef, ReactNode } from "react";
import type { HeadingLevel } from "../types";

export interface GoalCardProps extends Omit<ComponentPropsWithRef<"li">, "title"> {
  label?: ReactNode;
  title: ReactNode;
  children?: ReactNode;
  image?: ReactNode;
  link?: {
    url: string;
    text: ReactNode;
  };
  headingLevel?: HeadingLevel;
  /** Marks the parts that aren't editable text when the card is shown in the editor. */
  inEditor?: boolean;
}

const StyledListItem = styled("li", {
  base: {
    display: "flex",
    flexDirection: "column",
    background: "background.default",
  },
});

const ImageWrapper = styled("div", {
  base: {
    aspectRatio: "16/9",
    overflow: "hidden",
    "& img": {
      width: "full",
      height: "full",
      objectFit: "cover",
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
    paddingBlock: "large",
    paddingInline: "medium",
  },
});

const Label = styled(Text, {
  base: {
    background: "surface.action",
    color: "text.onAction",
    borderRadius: "small",
    paddingBlock: "4xsmall",
    paddingInline: "xsmall",
    textTransform: "uppercase",
  },
});

const Divider = styled("hr", {
  base: {
    width: "full",
    border: "0",
    borderBlockStart: "1px solid",
    borderColor: "stroke.default",
    opacity: "0.2",
  },
});

const Points = styled("div", {
  base: {
    alignSelf: "stretch",
    display: "flex",
    flexDirection: "column",
    gap: "xsmall",
    textStyle: "body.large",
    "& :is(p, ul, ol)": {
      marginBlock: "0",
    },
    "& ul": {
      display: "flex",
      flexDirection: "column",
      gap: "xsmall",
      listStyle: "none",
      marginInlineStart: "0",
      paddingInlineStart: "0",
    },
    "& ul > li": {
      position: "relative",
      minHeight: "[1lh]",
      marginBlock: "0",
      paddingInlineStart: "medium",
      _before: {
        content: "''",
        position: "absolute",
        insetInlineStart: "0",
        insetBlockStart: "[calc(0.5lh - token(sizes.xxsmall) / 2)]",
        width: "xxsmall",
        height: "xxsmall",
        borderRadius: "full",
        background: "icon.strong",
      },
    },
  },
});

const StyledSafeLinkButton = styled(SafeLinkButton, {
  base: {
    color: "text.default",
    textStyle: "body.medium",
    marginBlockStart: "auto",
  },
});

export const GoalCard = ({
  label,
  title,
  children,
  image,
  link,
  headingLevel: InternalHeading = "h3",
  inEditor,
  ...rest
}: GoalCardProps) => (
  <StyledListItem data-embed-type="goal-card" {...rest}>
    {!!image && <ImageWrapper contentEditable={inEditor ? false : undefined}>{image}</ImageWrapper>}
    <Content>
      {!!label && (
        <Label textStyle="label.small" fontWeight="bold" contentEditable={inEditor ? false : undefined}>
          {label}
        </Label>
      )}
      <Text asChild consumeCss textStyle="title.medium" fontWeight="bold">
        <InternalHeading contentEditable={inEditor ? false : undefined}>{title}</InternalHeading>
      </Text>
      <Divider contentEditable={inEditor ? false : undefined} />
      {!!children && <Points>{children}</Points>}
      {!!link?.url && (
        <StyledSafeLinkButton to={link.url} variant="link" contentEditable={inEditor ? false : undefined}>
          {link.text}
          <ArrowRightLine />
        </StyledSafeLinkButton>
      )}
    </Content>
  </StyledListItem>
);
