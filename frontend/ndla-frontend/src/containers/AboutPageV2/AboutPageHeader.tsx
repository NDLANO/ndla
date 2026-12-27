/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ArrowRightLine } from "@ndla/icons";
import { Heading, PageContent } from "@ndla/primitives";
import { SafeLinkButton } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import { HomeBreadcrumb, type SimpleBreadcrumbItem } from "@ndla/ui";
import type { ReactNode } from "react";
import { useTranslation } from "react-i18next";
import { SKIP_TO_CONTENT_ID } from "../../constants";

export interface AboutPageHeaderLink {
  id: number;
  title: string;
  to: string;
}

interface Props {
  title: ReactNode;
  introduction?: ReactNode;
  breadcrumbs?: SimpleBreadcrumbItem[];
  hero?: ReactNode;
  variant?: "frontpage" | "article";
  links?: AboutPageHeaderLink[];
}

const HeroWrapper = styled("div", {
  base: {
    "& img": {
      display: "block",
      width: "full",
      aspectRatio: "1440/550",
      objectFit: "cover",
    },
  },
});

const HeaderSection = styled("div", {
  base: {
    "--slant": "spacing.large",
    background: "surface.brand.1.moderate",
    clipPath: "polygon(0 0, 100% 0, 100% calc(100% - var(--slant)), 0 100%)",
    paddingBlockStart: "large",
    paddingBlockEnd: "[calc(var(--slant) + token(spacing.large))]",
    tablet: {
      "--slant": "spacing.xxlarge",
      paddingBlockStart: "xxlarge",
      paddingBlockEnd: "[calc(var(--slant) + token(spacing.xxlarge))]",
    },
    desktop: {
      "--slant": "spacing.4xlarge",
      paddingBlockEnd: "[calc(var(--slant) + token(spacing.3xlarge))]",
    },
  },
  variants: {
    breadcrumbs: {
      true: {},
      false: {
        desktop: {
          paddingBlockStart: "4xlarge",
        },
      },
    },
  },
});

const HeaderContent = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "medium",
    tablet: {
      gap: "large",
    },
    desktop: {
      gap: "xxlarge",
    },
  },
});

const TitleWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "small",
  },
});

const HeaderBody = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "medium",
    tablet: {
      gap: "large",
    },
    desktop: {
      flexDirection: "row",
      alignItems: "center",
      gap: "xxlarge",
      "& > *": {
        flex: "1",
      },
    },
  },
});

const LinkList = styled("ul", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "small",
    listStyle: "none",
    tablet: {
      flexDirection: "row",
      "& > li": {
        flex: "1",
      },
    },
    desktop: {
      flexDirection: "column",
      gap: "xxsmall",
      padding: "small",
    },
  },
});

const HeaderLink = styled(SafeLinkButton, {
  base: {
    width: "full",
    justifyContent: "space-between",
  },
});

const Introduction = styled("p", {
  base: {
    textStyle: "body.large",
    tablet: {
      textStyle: "body.xlarge",
    },
  },
  variants: {
    variant: {
      frontpage: {
        maxWidth: "surface.xxlarge",
      },
      article: {},
    },
  },
});

export const AboutPageHeader = ({ title, introduction, breadcrumbs, hero, variant = "frontpage", links }: Props) => {
  const { t } = useTranslation();
  const titleWrapper = (
    <TitleWrapper>
      <Heading id={SKIP_TO_CONTENT_ID} tabIndex={-1}>
        {title}
      </Heading>
      {!!introduction && <Introduction variant={variant}>{introduction}</Introduction>}
    </TitleWrapper>
  );

  return (
    <div>
      {!!hero && <HeroWrapper>{hero}</HeroWrapper>}
      <HeaderSection breadcrumbs={!!breadcrumbs?.length}>
        <PageContent variant={variant === "article" ? "content" : "page"}>
          <HeaderContent>
            {!!breadcrumbs?.length && <HomeBreadcrumb items={breadcrumbs} />}
            {links?.length ? (
              <HeaderBody>
                {titleWrapper}
                <nav aria-label={t("aboutPage.shortcuts")}>
                  <LinkList>
                    {links.map((link) => (
                      <li key={link.id}>
                        <HeaderLink to={link.to} variant="secondary">
                          {link.title}
                          <ArrowRightLine />
                        </HeaderLink>
                      </li>
                    ))}
                  </LinkList>
                </nav>
              </HeaderBody>
            ) : (
              titleWrapper
            )}
          </HeaderContent>
        </PageContent>
      </HeaderSection>
    </div>
  );
};
