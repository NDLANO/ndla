/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { ImageMetaInformationV3DTO } from "@ndla/types-backend/image-api";
import type { MetaData } from "./baseTypes";
import type { ContactCardEmbedAttributes, ContactSectionEmbedAttributes } from "./generated/embedAttributes";

export type ContactSectionEmbedData = ContactSectionEmbedAttributes;

export type ContactSectionMetaData = MetaData<ContactSectionEmbedData, undefined>;

export type ContactCardEmbedData = ContactCardEmbedAttributes;

export interface ContactCardMeta {
  image?: ImageMetaInformationV3DTO;
}

export type ContactCardMetaData = MetaData<ContactCardEmbedData, ContactCardMeta>;
