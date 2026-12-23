/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ArrowLeftLine, ArrowRightLine } from "@ndla/icons";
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
} from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import type { ImageMetaData } from "@ndla/types-embed";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { ImageEmbed } from "../Embed/ImageEmbed";

export const IMAGE_SLIDER_MIN_SLIDES = 2;
export const IMAGE_SLIDER_MAX_SLIDES = 10;

interface Props {
  embeds: ImageMetaData[];
  lang?: string;
}

const SliderWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "flex-start",
    width: "[744px]",
    maxWidth: "full",
    mobileWideDown: {
      width: "[545px]",
    },
    "& figure": {
      width: "full",
    },
    "& img": {
      aspectRatio: "24 / 17",
      objectFit: "cover",
      width: "full",
    },
  },
});

const ArrowButtonWrapper = styled("div", {
  base: {
    display: "flex",
    _pointerCoarse: {
      display: "none",
    },
  },
});

const ArrowPlaceholder = styled("div", {
  base: {
    display: "none",
    _pointerCoarse: {
      display: "block",
    },
  },
});

const focusFallback = (button: HTMLButtonElement | null, indicatorGroup: HTMLDivElement | null) => {
  if (button && !button.disabled) {
    button.focus();
    return;
  }
  indicatorGroup?.querySelector<HTMLButtonElement>("[data-current]")?.focus();
};

export const ImageSlider = ({ embeds, lang }: Props) => {
  const { t } = useTranslation();
  const [page, setPage] = useState(0);
  const prevRef = useRef<HTMLButtonElement>(null);
  const nextRef = useRef<HTMLButtonElement>(null);
  const indicatorGroupRef = useRef<HTMLDivElement>(null);
  const lastFocused = useRef<"prev" | "next" | undefined>(undefined);
  const trackFocus = useCallback((which: "prev" | "next") => () => (lastFocused.current = which), []);

  const slides = useMemo(() => embeds.slice(0, IMAGE_SLIDER_MAX_SLIDES), [embeds]);
  const count = slides.length;
  const lastPage = count - 1;

  const translations = useMemo(
    () => ({
      prevTrigger: t("imageSlider.prev"),
      nextTrigger: t("imageSlider.next"),
      indicator: (index: number) => t("imageSlider.goTo", { index: index + 1, count }),
      item: (index: number, itemCount: number) => t("imageSlider.slide", { index: index + 1, count: itemCount }),
    }),
    [t, count],
  );

  useEffect(() => {
    const active = document.activeElement;
    const focusIsLost = active === document.body || (active instanceof HTMLButtonElement && active.disabled);
    if (!focusIsLost) return;
    if (page === lastPage && lastFocused.current === "next") {
      focusFallback(prevRef.current, indicatorGroupRef.current);
    } else if (page === 0 && lastFocused.current === "prev") {
      focusFallback(nextRef.current, indicatorGroupRef.current);
    }
  }, [page, lastPage]);

  if (count < IMAGE_SLIDER_MIN_SLIDES) {
    return null;
  }

  return (
    <SliderWrapper>
      <CarouselRoot
        slideCount={count}
        page={page}
        onPageChange={(details) => setPage(details.page)}
        translations={translations}
        aria-label={t("imageSlider.label")}
        data-embed-type="image-slider"
      >
        <CarouselItemGroup tabIndex={0}>
          {slides.map((embed, index) => (
            <CarouselItem key={index} index={index} onFocus={() => setPage(index)}>
              <ImageEmbed embed={embed} lang={lang} />
            </CarouselItem>
          ))}
        </CarouselItemGroup>
        <CarouselControl
          onKeyDown={(e) => {
            if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
            e.preventDefault();
            const dir = e.key === "ArrowLeft" ? "prev" : "next";
            lastFocused.current = dir;
            setPage((p) => Math.min(lastPage, Math.max(0, p + (dir === "next" ? 1 : -1))));
          }}
        >
          <ArrowButtonWrapper>
            <CarouselPrevTrigger asChild>
              <IconButton variant="tertiary" ref={prevRef} onClick={trackFocus("prev")}>
                <ArrowLeftLine />
              </IconButton>
            </CarouselPrevTrigger>
          </ArrowButtonWrapper>
          <ArrowPlaceholder />
          <CarouselIndicatorGroup ref={indicatorGroupRef} tabIndex={-1}>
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
          <ArrowPlaceholder />
          <ArrowButtonWrapper>
            <CarouselNextTrigger asChild tabIndex={0}>
              <IconButton variant="tertiary" ref={nextRef} onClick={trackFocus("next")}>
                <ArrowRightLine />
              </IconButton>
            </CarouselNextTrigger>
          </ArrowButtonWrapper>
        </CarouselControl>
      </CarouselRoot>
    </SliderWrapper>
  );
};
