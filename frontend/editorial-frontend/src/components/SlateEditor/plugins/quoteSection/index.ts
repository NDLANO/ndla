/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { createVoidEmbedPlugin, createVoidEmbedSerializer } from "../sectionBlocks/voidEmbedBlock";
import { QUOTE_SECTION_ELEMENT_TYPE } from "./types";

export const quoteSectionSerializer = createVoidEmbedSerializer(QUOTE_SECTION_ELEMENT_TYPE);

export const quoteSectionPlugin = createVoidEmbedPlugin(QUOTE_SECTION_ELEMENT_TYPE);
