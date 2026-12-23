/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { ImageMetaInformationV3DTO } from "@ndla/types-backend/image-api";
import { Editor, Element, Node, type Path, Transforms } from "slate";
import { jsx as slatejsx } from "slate-hyperscript";
import { isImageElement } from "../image/queries";
import { isImageSliderElement } from "./queries";
import { IMAGE_SLIDER_ELEMENT_TYPE } from "./types";

export const defaultImageSliderBlock = () => slatejsx("element", { type: IMAGE_SLIDER_ELEMENT_TYPE }, [{ text: "" }]);

/**
 * Inserts a slide in the slider. An empty slider only holds an empty text node. It is removed when the first slide is
 * added, since text nodes in front of blocks are not valid.
 */
export const insertSlide = (editor: Editor, sliderPath: Path, slide: Element, index?: number) => {
  const slider = Node.get(editor, sliderPath);
  if (!isImageSliderElement(slider)) return;
  const slideCount = slider.children.filter((child) => Element.isElement(child)).length;
  const isEmpty = slideCount === 0;
  const at = sliderPath.concat(isEmpty ? 0 : Math.min(index ?? slideCount, slideCount));

  Editor.withoutNormalizing(editor, () => {
    Transforms.insertNodes(editor, slide, { at, select: false });
    if (isEmpty) {
      Transforms.removeNodes(editor, { at: sliderPath.concat(1) });
    }
  });
};

export const IMAGE_SLIDER_ASPECT_RATIO = 24 / 17;

const toPercent = (value: number) => Number(value.toFixed(4)).toString();

/**
 * Finds the largest centered crop with the slider's aspect ratio. Values are percentages of the image, like the crop
 * in the image editor. Returns undefined if the image already has the right ratio, or if it can't be cropped.
 */
export const getSlideCrop = (image: ImageMetaInformationV3DTO) => {
  const { width, height } = image.image.dimensions ?? {};
  const canCrop = !image.copyright.license.license.includes("ND") && !image.image.contentType.includes("svg");
  if (!canCrop || !width || !height) return undefined;

  const ratio = width / height;
  if (Math.abs(ratio - IMAGE_SLIDER_ASPECT_RATIO) < 0.01) return undefined;

  if (ratio > IMAGE_SLIDER_ASPECT_RATIO) {
    const cropWidth = ((height * IMAGE_SLIDER_ASPECT_RATIO) / width) * 100;
    const x = (100 - cropWidth) / 2;
    return {
      upperLeftX: toPercent(x),
      upperLeftY: "0",
      lowerRightX: toPercent(x + cropWidth),
      lowerRightY: "100",
    };
  }
  const cropHeight = (width / IMAGE_SLIDER_ASPECT_RATIO / height) * 100;
  const y = (100 - cropHeight) / 2;
  return {
    upperLeftX: "0",
    upperLeftY: toPercent(y),
    lowerRightX: "100",
    lowerRightY: toPercent(y + cropHeight),
  };
};

/** Crops a new slide to the slider's aspect ratio. */
export const withSlideCrop = (slide: Element): Element => {
  if (!isImageElement(slide) || !slide.data?.metaData) return slide;
  const crop = getSlideCrop(slide.data.metaData as ImageMetaInformationV3DTO);
  return crop ? { ...slide, data: { ...slide.data, ...crop } } : slide;
};
