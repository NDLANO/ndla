/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Heading, PageContent, Text } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { HomeBreadcrumb, type SimpleBreadcrumbItem } from "@ndla/ui";
import { SKIP_TO_CONTENT_ID } from "../../constants";

interface Props {
  title: string;
  introduction: string;
  breadcrumbs: SimpleBreadcrumbItem[];
  imageSrc: string;
  imageSrcSet: string;
}

const HeroImage = styled("img", {
  base: {
    display: "block",
    width: "full",
    aspectRatio: "1440/550",
    objectFit: "cover",
    objectPosition: "bottom",
    filter: "[brightness(0.8)]",
  },
});

const HeaderSection = styled("div", {
  base: {
    "--slant": "spacing.large",
    background: "surface.brand.1.moderate",
    clipPath: "polygon(0 0, 100% 0, 100% calc(100% - var(--slant)), 0 100%)",
    paddingBlockStart: "xxlarge",
    paddingBlockEnd: "[calc(var(--slant) + token(spacing.xxlarge))]",
    tablet: {
      "--slant": "spacing.xxlarge",
    },
    desktop: {
      "--slant": "spacing.4xlarge",
      paddingBlockEnd: "[calc(var(--slant) + token(spacing.3xlarge))]",
    },
  },
});

const HeaderContent = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xxlarge",
  },
});

const TitleWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xsmall",
  },
});

const Introduction = styled(Text, {
  base: {
    maxWidth: "surface.contentMax",
  },
});

export const StrategyHeader = ({ title, introduction, breadcrumbs, imageSrc, imageSrcSet }: Props) => (
  <div>
    <HeroImage
      src={imageSrc}
      srcSet={imageSrcSet}
      sizes="100vw"
      alt=""
      width={2880}
      height={1094}
      fetchPriority="high"
    />
    <HeaderSection>
      <PageContent variant="page">
        <HeaderContent>
          <HomeBreadcrumb items={breadcrumbs} />
          <TitleWrapper>
            <Heading id={SKIP_TO_CONTENT_ID} tabIndex={-1}>
              {title}
            </Heading>
            <Introduction textStyle="body.xlarge">{introduction}</Introduction>
          </TitleWrapper>
        </HeaderContent>
      </PageContent>
    </HeaderSection>
  </div>
);
