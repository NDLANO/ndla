/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { AddLine, ArrowLeftLine, ArrowRightLine, ArrowUpDownLine, InformationLine } from "@ndla/icons";
import {
  CarouselContext,
  CarouselControl,
  CarouselIndicator,
  CarouselIndicatorGroup,
  CarouselItem,
  CarouselItemGroup,
  CarouselNextTrigger,
  CarouselPrevTrigger,
  Button,
  CarouselRoot,
  IconButton,
  MessageBox,
  Text,
} from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { IMAGE_SLIDER_MAX_SLIDES, IMAGE_SLIDER_MIN_SLIDES } from "@ndla/ui";
import { Children, useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import type { Editor, Element } from "slate";
import { ReactEditor, type RenderElementProps } from "slate-react";
import { useToast } from "../../../ToastContext";
import { useArticleLanguage } from "../../ArticleLanguageProvider";
import SlateVisualElementPicker from "../blockPicker/SlateVisualElementPicker";
import { ImageSliderProvider } from "./ImageSliderContext";
import { ImageSliderReorderList } from "./ImageSliderReorderList";
import type { ImageSliderElement } from "./types";
import { insertSlide, withSlideCrop } from "./utils";

interface Props extends RenderElementProps {
  element: ImageSliderElement;
  editor: Editor;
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

const Header = styled("div", {
  base: {
    display: "flex",
    justifyContent: "space-between",
  },
});

const EmptyState = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "large",
    paddingBlock: "xxlarge",
    paddingInline: "medium",
    background: "background.default",
    boxShadow: "xsmall",
    textAlign: "center",
  },
});

const EmptyIllustration = styled("img", {
  base: {
    display: "block",
    maxWidth: "full",
    height: "auto",
  },
});

const EmptyTextWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xxsmall",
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

export const SlateImageSlider = ({ element, editor, attributes, children }: Props) => {
  const { t } = useTranslation();
  const toaster = useToast();
  const language = useArticleLanguage();
  const [page, setPage] = useState(0);
  const [pickerOpen, setPickerOpen] = useState(false);
  const [reorderRequested, setReorderRequested] = useState(false);
  const slides = useMemo(() => Children.toArray(children), [children]);
  const count = element.children.filter((child) => "type" in child).length;
  const isReordering = reorderRequested && count >= IMAGE_SLIDER_MIN_SLIDES;

  const translations = useMemo(
    () => ({
      prevTrigger: t("imageSlider.prev"),
      nextTrigger: t("imageSlider.next"),
      indicator: (index: number) => t("imageSlider.goTo", { index: index + 1, count }),
      item: (index: number, itemCount: number) => t("imageSlider.slide", { index: index + 1, count: itemCount }),
    }),
    [t, count],
  );

  const onInsertSlide = (slide: Element) => {
    insertSlide(editor, ReactEditor.findPath(editor, element), withSlideCrop(slide));
    toaster.create({
      description: t("imageSliderForm.added", { index: count + 1, count: count + 1 }),
      type: "info",
    });
    setPage(count);
  };

  const header = (
    <Header>
      <Button
        variant="secondary"
        size="small"
        onMouseDown={(e) => e.preventDefault()}
        onClick={() => setPickerOpen(true)}
        disabled={count >= IMAGE_SLIDER_MAX_SLIDES}
        data-testid="add-image-slider-image"
      >
        <AddLine />
        {t("imageSliderForm.add")}
      </Button>
      {count >= IMAGE_SLIDER_MIN_SLIDES || isReordering ? (
        <Button
          variant="secondary"
          size="small"
          css={isReordering ? { background: "surface.actionSubtle.active" } : undefined}
          onMouseDown={(e) => e.preventDefault()}
          onClick={() => setReorderRequested(!isReordering)}
          data-testid="image-slider-reorder"
        >
          <ArrowUpDownLine />
          {isReordering ? t("imageSliderForm.done") : t("imageSliderForm.changeOrder")}
        </Button>
      ) : null}
    </Header>
  );

  const picker = (
    <SlateVisualElementPicker
      isOpen={pickerOpen}
      articleLanguage={language}
      resource="image"
      onVisualElementClose={() => setPickerOpen(false)}
      onInsertBlock={onInsertSlide}
    />
  );

  if (count === 0) {
    return (
      <ImageSliderProvider value={true}>
        <SliderWrapper {...attributes} contentEditable={false}>
          {header}
          {picker}
          <EmptyState>
            <EmptyIllustration src="/static/skeleton-image.svg" alt="" width={602} height={58} aria-hidden />
            <EmptyTextWrapper>
              <Text textStyle="title.small">{t("imageSliderForm.emptyTitle")}</Text>
              <Text textStyle="body.small" color="text.subtle">
                {t("imageSliderForm.emptyDescription")}
              </Text>
            </EmptyTextWrapper>
          </EmptyState>
          <HiddenChildren>{children}</HiddenChildren>
        </SliderWrapper>
      </ImageSliderProvider>
    );
  }

  if (isReordering) {
    return (
      <ImageSliderProvider value={true}>
        <SliderWrapper {...attributes} contentEditable={false}>
          {header}
          {picker}
          <ImageSliderReorderList editor={editor} element={element} language={language} />
          <HiddenChildren>{children}</HiddenChildren>
        </SliderWrapper>
      </ImageSliderProvider>
    );
  }

  return (
    <ImageSliderProvider value={true}>
      <SliderWrapper {...attributes} contentEditable={false}>
        {header}
        {picker}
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
    </ImageSliderProvider>
  );
};
