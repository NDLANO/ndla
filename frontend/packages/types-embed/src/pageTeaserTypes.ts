/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { ImageMetaInformationV3DTO } from "@ndla/types-backend/image-api";
import type { MetaData } from "./baseTypes";

export interface PageTeaserEmbedData {
  resource: "page-teaser";
  title: string;
  headingLevel?: "h2" | "h3" | "h4";
  imageId?: string;
  alt?: string;
  imageSide?: "left" | "right";
  background?: "neutral" | "brand1";
  url?: string;
  urlText?: string;
}

export interface PageTeaserMeta {
  image?: ImageMetaInformationV3DTO;
}

export type PageTeaserMetaData = MetaData<PageTeaserEmbedData, PageTeaserMeta>;
