/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { ImageMetaInformationV3DTO } from "@ndla/types-backend/image-api";
import { getSlideCrop, IMAGE_SLIDER_ASPECT_RATIO } from "../utils";

const image = (width: number, height: number, license = "CC-BY-4.0", contentType = "image/jpeg") =>
  ({
    copyright: { license: { license } },
    image: { dimensions: { width, height }, contentType },
  }) as ImageMetaInformationV3DTO;

const cropRatio = (crop: NonNullable<ReturnType<typeof getSlideCrop>>, width: number, height: number) =>
  ((Number(crop.lowerRightX) - Number(crop.upperLeftX)) * width) /
  ((Number(crop.lowerRightY) - Number(crop.upperLeftY)) * height);

describe("getSlideCrop", () => {
  test("crops wide images from the sides, centered", () => {
    const crop = getSlideCrop(image(2000, 1000))!;
    expect(crop.upperLeftY).toBe("0");
    expect(crop.lowerRightY).toBe("100");
    expect(Number(crop.upperLeftX)).toBeCloseTo(100 - Number(crop.lowerRightX), 3);
    expect(cropRatio(crop, 2000, 1000)).toBeCloseTo(IMAGE_SLIDER_ASPECT_RATIO, 2);
  });

  test("crops tall images from top and bottom, centered", () => {
    const crop = getSlideCrop(image(1000, 2000))!;
    expect(crop.upperLeftX).toBe("0");
    expect(crop.lowerRightX).toBe("100");
    expect(Number(crop.upperLeftY)).toBeCloseTo(100 - Number(crop.lowerRightY), 3);
    expect(cropRatio(crop, 1000, 2000)).toBeCloseTo(IMAGE_SLIDER_ASPECT_RATIO, 2);
  });

  test("leaves images with the right ratio alone", () => {
    expect(getSlideCrop(image(2400, 1700))).toBeUndefined();
  });

  test("does not crop images that can't be modified", () => {
    expect(getSlideCrop(image(2000, 1000, "CC-BY-ND-4.0"))).toBeUndefined();
    expect(getSlideCrop(image(2000, 1000, "CC-BY-4.0", "image/svg+xml"))).toBeUndefined();
  });
});
