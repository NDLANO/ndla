/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import {
  createContainerCardPlugin,
  createContainerEmbedPlugin,
  createContainerEmbedSerializer,
} from "../sectionBlocks/containerEmbedBlock";
import { createVoidEmbedSerializer } from "../sectionBlocks/voidEmbedBlock";
import { CONTACT_CARD_ELEMENT_TYPE, CONTACT_SECTION_ELEMENT_TYPE } from "./types";

export const contactSectionSerializer = createContainerEmbedSerializer(CONTACT_SECTION_ELEMENT_TYPE);
export const contactCardSerializer = createVoidEmbedSerializer(CONTACT_CARD_ELEMENT_TYPE);

export const contactSectionPlugin = createContainerEmbedPlugin(CONTACT_SECTION_ELEMENT_TYPE, CONTACT_CARD_ELEMENT_TYPE);
export const contactCardPlugin = createContainerCardPlugin(
  CONTACT_CARD_ELEMENT_TYPE,
  CONTACT_SECTION_ELEMENT_TYPE,
  "name",
);
