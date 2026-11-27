/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { styled } from "@ndla/styled-system/jsx";

const Illustration = styled("img", {
  base: {
    display: "block",
  },
});

const HeartClickImage = styled(Illustration, {
  base: {
    maxWidth: "none",
    marginBlockStart: "-xxsmall",
    marginBlockEnd: "-5xsmall",
    marginInlineEnd: "-xxsmall",
  },
});

export const HeartClickIllustration = () => (
  <picture>
    <source srcSet="/static/myndla/heart-click.svg" media="(prefers-reduced-motion: reduce)" />
    <HeartClickImage src="/static/myndla/heart-click-animated.svg" alt="" width={200} height={116} loading="lazy" />
  </picture>
);

export const HeartArticleIllustration = () => (
  <Illustration src="/static/myndla/heart-article.svg" alt="" width={180} height={129} loading="lazy" />
);
