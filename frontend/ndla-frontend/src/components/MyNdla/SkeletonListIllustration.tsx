/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { styled } from "@ndla/styled-system/jsx";

type Variant = "article" | "folder" | "learningpath" | "quiz";

const Illustration = styled("img", {
  base: {
    display: "block",
    maxWidth: "full",
    height: "auto",
  },
});

interface Props {
  variant: Variant;
}

export const SkeletonListIllustration = ({ variant }: Props) => (
  <Illustration src={`/static/myndla/skeleton-${variant}.svg`} alt="" width={602} height={58} loading="lazy" />
);
