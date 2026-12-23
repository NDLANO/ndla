/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ArrowLeftLine, ArrowRightLine, InformationLine } from "@ndla/icons";
import {
  CarouselContext,
  CarouselControl,
  CarouselIndicator,
  CarouselIndicatorGroup,
  CarouselItem,
  CarouselItemGroup,
  CarouselNextTrigger,
  CarouselPrevTrigger,
  CarouselRoot,
  IconButton,
  MessageBox,
  Text,
} from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { IMAGE_SLIDER_MIN_SLIDES } from "@ndla/ui";
import { Children, useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import type { RenderElementProps } from "slate-react";
import type { ImageSliderElement } from "./types";

interface Props extends RenderElementProps {
  element: ImageSliderElement;
}

const SliderWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "small",
    width: "[744px]",
    maxWidth: "full",
    padding: "small",
    border: "1px dashed",
    borderColor: "stroke.default",
  },
});

const EmptyState = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "xsmall",
    padding: "xlarge",
    background: "background.default",
    boxShadow: "xsmall",
  },
});

const HiddenChildren = styled("div", {
  base: {
    position: "absolute",
    height: "0",
    overflow: "hidden",
    opacity: "0",
  },
});

export const SlateImageSlider = ({ element, attributes, children }: Props) => {
  const { t } = useTranslation();
  const [page, setPage] = useState(0);
  const slides = useMemo(() => Children.toArray(children), [children]);
  const count = element.children.filter((child) => "type" in child).length;

  const translations = useMemo(
    () => ({
      prevTrigger: t("imageSlider.prev"),
      nextTrigger: t("imageSlider.next"),
      indicator: (index: number) => t("imageSlider.goTo", { index: index + 1, count }),
      item: (index: number, itemCount: number) => t("imageSlider.slide", { index: index + 1, count: itemCount }),
    }),
    [t, count],
  );

  if (count === 0) {
    return (
      <SliderWrapper {...attributes} contentEditable={false}>
        <EmptyState>
          <Text textStyle="title.small" fontWeight="bold">
            {t("imageSliderForm.emptyTitle")}
          </Text>
          <Text textStyle="body.small" color="text.subtle" css={{ textAlign: "center" }}>
            {t("imageSliderForm.emptyDescription")}
          </Text>
        </EmptyState>
        <HiddenChildren>{children}</HiddenChildren>
      </SliderWrapper>
    );
  }

  return (
    <SliderWrapper {...attributes} contentEditable={false}>
      <CarouselRoot
        slideCount={count}
        page={Math.min(page, count - 1)}
        onPageChange={(details) => setPage(details.page)}
        translations={translations}
        aria-label={t("imageSlider.label")}
      >
        <CarouselItemGroup>
          {slides.map((slide, index) => (
            <CarouselItem key={index} index={index}>
              {slide}
            </CarouselItem>
          ))}
        </CarouselItemGroup>
        <CarouselControl>
          <CarouselPrevTrigger asChild>
            <IconButton variant="tertiary">
              <ArrowLeftLine />
            </IconButton>
          </CarouselPrevTrigger>
          <CarouselIndicatorGroup>
            <CarouselContext>
              {(api) =>
                api.pageSnapPoints.map((_, index) => (
                  <CarouselIndicator
                    key={index}
                    index={index}
                    tabIndex={-1}
                    aria-current={api.page === index ? "true" : undefined}
                  />
                ))
              }
            </CarouselContext>
          </CarouselIndicatorGroup>
          <CarouselNextTrigger asChild>
            <IconButton variant="tertiary">
              <ArrowRightLine />
            </IconButton>
          </CarouselNextTrigger>
        </CarouselControl>
      </CarouselRoot>
      {count < IMAGE_SLIDER_MIN_SLIDES && (
        <MessageBox variant="warning">
          <InformationLine />
          <Text>{t("imageSliderForm.minWarning", { count: IMAGE_SLIDER_MIN_SLIDES })}</Text>
        </MessageBox>
      )}
    </SliderWrapper>
  );
};
