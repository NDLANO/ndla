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
import type { ReactNode } from "react";
import type { HeadingLevel } from "../types";

export interface GoalCardProps {
  label: ReactNode;
  title: ReactNode;
  points: ReactNode[];
  image?: ReactNode;
  link?: {
    url: string;
    text: ReactNode;
  };
  headingLevel?: HeadingLevel;
  className?: string;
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

const PointList = styled("ul", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xsmall",
    listStyle: "none",
  },
});

const Point = styled("li", {
  base: {
    position: "relative",
    paddingInlineStart: "medium",
    textStyle: "body.large",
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
});

const StyledSafeLinkButton = styled(SafeLinkButton, {
  base: {
    color: "text.default",
    marginBlockStart: "auto",
  },
});

export const GoalCard = ({
  label,
  title,
  points,
  image,
  link,
  headingLevel: InternalHeading = "h3",
  className,
}: GoalCardProps) => (
  <StyledListItem className={className} data-embed-type="goal-card">
    {!!image && <ImageWrapper>{image}</ImageWrapper>}
    <Content>
      <Label textStyle="label.small" fontWeight="bold">
        {label}
      </Label>
      <Text asChild consumeCss textStyle="title.medium" fontWeight="bold">
        <InternalHeading>{title}</InternalHeading>
      </Text>
      <Divider />
      <PointList>
        {points.map((point, index) => (
          <Point key={index}>{point}</Point>
        ))}
      </PointList>
      {!!link?.url && (
        <StyledSafeLinkButton to={link.url} variant="link">
          {link.text}
          <ArrowRightLine />
        </StyledSafeLinkButton>
      )}
    </Content>
  </StyledListItem>
);
