/**
 * Copyright (c) 2023-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { styled } from "@ndla/styled-system/jsx";
import type { StyledVariantProps } from "@ndla/styled-system/types";
import type { ComponentProps, ReactNode } from "react";

// Cells marked with data-fill="true" span the whole row when they are the last cell and start a new row,
// i.e. when they are alone in their row. Selectors are written out per column count for Panda's static extraction.
const GridContainer = styled("div", {
  base: {
    display: "grid",
    justifyContent: "center",
    borderRadius: "xsmall",
    gridRowGap: "large",
    gridColumnGap: "medium",
    width: "full",
    minWidth: "surface.xxsmall",
    gridTemplateColumns: "repeat(2, minmax(0, 1fr))",

    "& div[data-embed-type='pitch']": {
      height: "full",
      "& > :last-child": {
        marginTop: "auto",
      },
    },
    tabletDown: {
      gridTemplateColumns: "repeat(1, minmax(0, 1fr))",
    },
    tabletToDesktop: {
      gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
      "& > [data-fill='true']:last-child:nth-child(2n+1)": { gridColumn: "1 / -1" },
      "& > div:nth-child(3):last-child": {
        display: "flex",
        flexFlow: "column",
        justifyContent: "center",
        alignItems: "center",
        gridColumn: "span 2",
      },
    },
  },
  variants: {
    columns: {
      "2": { desktop: { "& > [data-fill='true']:last-child:nth-child(2n+1)": { gridColumn: "1 / -1" } } },
      "2x2": { desktop: { "& > [data-fill='true']:last-child:nth-child(2n+1)": { gridColumn: "1 / -1" } } },
      "3": {
        desktop: {
          gridTemplateColumns: "repeat(3, minmax(0, 1fr))",
          "& > [data-fill='true']:last-child:nth-child(3n+1)": { gridColumn: "1 / -1" },
        },
      },
      "4": {
        desktop: {
          gridTemplateColumns: "repeat(4, minmax(0, 1fr))",
          "& > [data-fill='true']:last-child:nth-child(4n+1)": { gridColumn: "1 / -1" },
        },
      },
    },
    border: {
      lightBlue: {
        padding: "xsmall",
        border: "1px solid",
        borderColor: "stroke.subtle",
      },
    },
    cellPadding: {
      none: {
        "& [data-embed-type='grid-cell']": {
          padding: "0",
        },
      },
    },
  },
});

const StyledGridItem = styled("div", {
  base: {
    padding: "medium",
  },
  variants: {
    border: {
      true: {
        outline: "1px solid",
        outlineColor: "stroke.subtle",
      },
    },
  },
});

type GridVariantProps = NonNullable<StyledVariantProps<typeof GridContainer>>;

export interface GridProps extends ComponentProps<"div">, GridVariantProps {
  children?: ReactNode[];
  columns: NonNullable<GridVariantProps["columns"]>;
}

type GridItemVariantProps = NonNullable<StyledVariantProps<typeof StyledGridItem>>;

export interface GridItemProps extends ComponentProps<"div">, GridItemVariantProps {}

export const Grid = ({ columns, border, children, ...rest }: GridProps) => {
  return (
    <GridContainer data-embed-type="grid" border={border} columns={columns} {...rest}>
      {children}
    </GridContainer>
  );
};

export const GridItem = ({ border, children, ...rest }: GridItemProps) => {
  return (
    <StyledGridItem data-embed-type="grid-cell" border={border} {...rest}>
      {children}
    </StyledGridItem>
  );
};
