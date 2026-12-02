/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ListItemHeading, ListItemRoot } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";

// Wrapping this in styled() again stops the overrides from merging with the ListItem recipe; pass extra styles through the css prop instead.
export const MyNdlaListItemRoot = styled(ListItemRoot, {
  base: {
    borderStyle: "none",
    paddingInline: "xsmall",
    _hover: {
      backgroundColor: "background.default",
    },
    _active: {
      backgroundColor: "background.default",
    },
  },
});

export const MyNdlaListItemHeading = styled(ListItemHeading, {
  base: {
    textStyle: "label.medium",
    fontWeight: "normal",
    color: "text.default",
    textDecoration: "none",
    lineClamp: "2",
    overflowWrap: "anywhere",
    "&:is(a)": {
      _hover: {
        textDecoration: "underline",
      },
    },
  },
});
