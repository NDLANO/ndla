/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { type HTMLArkProps, ark } from "@ark-ui/react/factory";
import { css, cva } from "@ndla/styled-system/css";
import { styled } from "@ndla/styled-system/jsx";
import type { RecipeVariantProps, StyledProps } from "@ndla/styled-system/types";
import { forwardRef } from "react";

const backgroundBlockRecipe = cva({
  base: {
    position: "relative",
    clear: "both",
    paddingBlock: "xxlarge",
    backgroundColor: "var(--background-block-color)",
    tabletDown: {
      paddingBlock: "xlarge",
    },
  },
  variants: {
    variant: {
      neutral: {
        "--background-block-color": "colors.transparent",
      },
      colored: {
        "--background-block-color": "colors.surface.brand.1.subtle",
      },
    },
    bleed: {
      // Extends the background color horizontally to the edges of the viewport, without affecting
      // the width of the content or causing horizontal scroll. box-shadow does not contribute to scrollable overflow,
      // and clip-path removes the vertical part of the shadow.
      true: {
        boxShadow: "[0 0 0 100vmax var(--background-block-color)]",
        clipPath: "[inset(0 -100vmax)]",
        _print: {
          boxShadow: "none",
          clipPath: "none",
          paddingInline: "medium",
        },
      },
      false: {
        paddingInline: "medium",
      },
    },
  },
  defaultVariants: {
    variant: "neutral",
    bleed: true,
  },
});

export type BackgroundBlockVariantProps = NonNullable<RecipeVariantProps<typeof backgroundBlockRecipe>>;

export type BackgroundBlockVariant = NonNullable<BackgroundBlockVariantProps["variant"]>;

export interface BackgroundBlockProps extends HTMLArkProps<"div">, StyledProps, BackgroundBlockVariantProps {}

const StyledBackgroundBlock = styled(ark.div, {}, { baseComponent: true });

export const BackgroundBlock = forwardRef<HTMLDivElement, BackgroundBlockProps>(
  ({ variant, bleed, css: cssProp, ...props }, ref) => (
    <StyledBackgroundBlock
      data-embed-type="background-block"
      data-variant={variant ?? "neutral"}
      css={css.raw(backgroundBlockRecipe.raw({ variant, bleed }), cssProp)}
      {...props}
      ref={ref}
    />
  ),
);
