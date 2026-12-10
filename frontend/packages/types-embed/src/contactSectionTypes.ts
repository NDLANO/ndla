/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { ImageMetaInformationV3DTO } from "@ndla/types-backend/image-api";
import type { MetaData } from "./baseTypes";

export interface ContactSectionEmbedData {
  resource: "contact-section";
  title: string;
  description?: string;
  background?: "neutral" | "brand1";
}

export type ContactSectionMetaData = MetaData<ContactSectionEmbedData, undefined>;

export interface ContactCardEmbedData {
  resource: "contact-card";
  name: string;
  jobTitle?: string;
  email?: string;
  description?: string;
  url?: string;
  imageId?: string;
  alt?: string;
}

export interface ContactCardMeta {
  image?: ImageMetaInformationV3DTO;
}

export type ContactCardMetaData = MetaData<ContactCardEmbedData, ContactCardMeta>;
