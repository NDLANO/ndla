/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { ContactCardEmbedData, ContactSectionEmbedData } from "@ndla/types-embed";
import type { Descendant } from "slate";

export interface ContactSectionElement {
  type: "contact-section";
  data?: ContactSectionEmbedData;
  isFirstEdit?: boolean;
  children: Descendant[];
}

export interface ContactCardElement {
  type: "contact-card";
  data?: ContactCardEmbedData;
  isFirstEdit?: boolean;
  children: Descendant[];
}

export const CONTACT_SECTION_ELEMENT_TYPE = "contact-section";
export const CONTACT_CARD_ELEMENT_TYPE = "contact-card";
