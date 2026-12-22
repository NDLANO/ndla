/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Carousel, carouselAnatomy } from "@ark-ui/react/carousel";
import { sva } from "@ndla/styled-system/css";
import { createSlotRecipeContext } from "@ndla/styled-system/jsx";
import type { StyledProps } from "@ndla/styled-system/types";
import type { RefAttributes } from "react";

const carouselRecipe = sva({
  slots: carouselAnatomy.keys(),
  base: {
    root: {
      display: "flex",
      flexDirection: "column",
      width: "full",
    },
    itemGroup: {
      width: "full",
      scrollbarWidth: "[none]",
      "&::-webkit-scrollbar": {
        display: "none",
      },
    },
    control: {
      display: "flex",
      alignItems: "center",
      justifyContent: "space-between",
      minHeight: "large",
    },
    prevTrigger: {
      _disabled: {
        visibility: "hidden",
      },
    },
    nextTrigger: {
      _disabled: {
        visibility: "hidden",
      },
    },
    indicatorGroup: {
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
    },
    indicator: {
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      minWidth: "medium",
      height: "medium",
      paddingInline: "4xsmall",
      cursor: "pointer",
      background: "transparent",
      border: "none",
      borderRadius: "small",
      transitionProperty: "[padding]",
      transitionDuration: "normal",
      transitionTimingFunction: "default",
      _after: {
        content: '""',
        display: "block",
        width: "xxsmall",
        height: "xxsmall",
        borderRadius: "small",
        background: "icon.subtle",
        transitionProperty: "[width, background-color]",
        transitionDuration: "normal",
        transitionTimingFunction: "default",
      },
      "&[data-current]": {
        paddingInline: "xxsmall",
        _after: {
          width: "medium",
          background: "icon.strong",
        },
      },
      _focusVisible: {
        outline: "none",
        _after: {
          outline: "1px solid",
          outlineColor: "icon.strong",
          outlineOffset: "[1px]",
        },
      },
      _motionReduce: {
        transition: "[none]",
        _after: {
          transition: "[none]",
        },
      },
    },
  },
});

const { withProvider, withContext } = createSlotRecipeContext(carouselRecipe);

export interface CarouselRootProps extends Carousel.RootProps, StyledProps, RefAttributes<HTMLDivElement> {}

export const CarouselRoot = withProvider(Carousel.Root, "root", { baseComponent: true });

export const CarouselItemGroup = withContext(Carousel.ItemGroup, "itemGroup", { baseComponent: true });

export const CarouselItem = withContext(Carousel.Item, "item", { baseComponent: true });

export const CarouselControl = withContext(Carousel.Control, "control", { baseComponent: true });

export const CarouselPrevTrigger = withContext(Carousel.PrevTrigger, "prevTrigger", { baseComponent: true });

export const CarouselNextTrigger = withContext(Carousel.NextTrigger, "nextTrigger", { baseComponent: true });

export const CarouselIndicatorGroup = withContext(Carousel.IndicatorGroup, "indicatorGroup", {
  baseComponent: true,
});

export const CarouselIndicator = withContext(Carousel.Indicator, "indicator", { baseComponent: true });

export const CarouselContext = Carousel.Context;
