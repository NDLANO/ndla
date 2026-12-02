/**
 * Copyright (c) 2022-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ListItemContent, ListItemImage, type ListItemVariantProps, Skeleton, Text } from "@ndla/primitives";
import { SafeLink } from "@ndla/safelink";
import { css, cva } from "@ndla/styled-system/css";
import { styled } from "@ndla/styled-system/jsx";
import { linkOverlay } from "@ndla/styled-system/patterns";
import type { ReactNode } from "react";
import { useTranslation } from "react-i18next";
import { useListItemTraits } from "../../util/listItemTraits";
import { ContentTypeFallbackIcon } from "../ContentTypeFallbackIcon";
import { MyNdlaListItemHeading, MyNdlaListItemRoot } from "./MyNdlaListItem";

export interface ListResourceProps {
  id: string;
  link: string;
  title: string;
  resourceImage: { src: string | undefined; alt: string };
  resourceTypes?: { id: string; name: string }[];
  menu?: ReactNode;
  traits?: string[] | null;
  storedResourceType?: string;
  isLoading?: boolean;
  isSelected?: boolean;
}

const StyledListItemContent = styled(ListItemContent, {
  base: {
    tabletDown: {
      flexDirection: "column",
      alignItems: "flex-start",
    },
  },
});

const MenuWrapper = styled("div", {
  base: {
    position: "relative",
  },
});

const StyledListItemImage = styled(ListItemImage, {
  base: {
    minHeight: "24",
    maxHeight: "24",
    minWidth: "32",
    maxWidth: "32",
    tabletDown: {
      display: "none",
    },
  },
  variants: {
    isFallback: {
      true: {
        background: "surface.subtle",
        border: "1px solid",
        borderColor: "stroke.discrete",
        borderRadius: "xsmall",
      },
    },
  },
});

const TraitsText = styled(Text, {
  base: {
    flexShrink: "0",
    tablet: {
      maxWidth: "2/5",
      textAlign: "end",
    },
  },
});

const loadingListItemRootCss = css.raw({
  width: "full",
  pointerEvents: "none",
});

const listItemRootRecipe = cva({
  base: {
    width: "full",
    tabletDown: {
      "& picture": {
        display: "none",
      },
    },
  },
  variants: {
    isSelected: {
      true: {
        backgroundColor: "surface.action.brand.1.selected",
        _hover: {
          backgroundColor: "surface.action.brand.1.selected",
        },
        _active: {
          backgroundColor: "surface.action.brand.1.selected",
        },
      },
      false: {},
    },
  },
});

const StyledContentTypeFallbackIcon = styled(ContentTypeFallbackIcon, {
  base: {
    tabletDown: {
      display: "none",
    },
  },
});

export const ListResource = ({
  id,
  link,
  title,
  resourceImage,
  resourceTypes,
  menu,
  traits,
  storedResourceType,
  isLoading = false,
  isSelected,
  nonInteractive,
}: ListResourceProps & ListItemVariantProps) => {
  const { t } = useTranslation();

  const listItemTraits = useListItemTraits({ traits, resourceTypes, resourceType: storedResourceType });

  if (isLoading) {
    return (
      <MyNdlaListItemRoot
        aria-label={t("loading")}
        aria-busy={true}
        nonInteractive={nonInteractive}
        css={loadingListItemRootCss}
      >
        <Skeleton>
          <StyledListItemImage alt="" />
        </Skeleton>
        <Skeleton css={{ width: "2/5" }}>
          <MyNdlaListItemHeading>&nbsp;</MyNdlaListItemHeading>
        </Skeleton>
      </MyNdlaListItemRoot>
    );
  }

  return (
    <MyNdlaListItemRoot id={id} nonInteractive={nonInteractive} css={listItemRootRecipe.raw({ isSelected })}>
      <StyledListItemImage
        src={resourceImage.src}
        alt=""
        isFallback={!resourceImage.src}
        fallbackElement={<StyledContentTypeFallbackIcon contentType={storedResourceType} />}
      />
      <StyledListItemContent>
        {nonInteractive ? (
          <MyNdlaListItemHeading color={!storedResourceType ? "text.subtle" : undefined}>{title}</MyNdlaListItemHeading>
        ) : (
          <MyNdlaListItemHeading
            asChild
            consumeCss
            css={linkOverlay.raw()}
            color={!storedResourceType ? "text.subtle" : undefined}
          >
            <SafeLink to={link}>{title}</SafeLink>
          </MyNdlaListItemHeading>
        )}
        {!!listItemTraits.length && (
          <TraitsText textStyle="label.xsmall" color="text.subtle">
            {listItemTraits.join(", ")}
          </TraitsText>
        )}
      </StyledListItemContent>
      {menu ? <MenuWrapper>{menu}</MenuWrapper> : null}
    </MyNdlaListItemRoot>
  );
};
