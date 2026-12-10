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
import { NEWSLETTER_LINK_ELEMENT_TYPE, NEWSLETTER_LINKS_ELEMENT_TYPE } from "./types";

export const newsletterLinksSerializer = createContainerEmbedSerializer(NEWSLETTER_LINKS_ELEMENT_TYPE);
export const newsletterLinkSerializer = createVoidEmbedSerializer(NEWSLETTER_LINK_ELEMENT_TYPE);

export const newsletterLinksPlugin = createContainerEmbedPlugin(
  NEWSLETTER_LINKS_ELEMENT_TYPE,
  NEWSLETTER_LINK_ELEMENT_TYPE,
);
export const newsletterLinkPlugin = createContainerCardPlugin(
  NEWSLETTER_LINK_ELEMENT_TYPE,
  NEWSLETTER_LINKS_ELEMENT_TYPE,
);
