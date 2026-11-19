/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { MetaData } from "./baseTypes";
import type { CallToActionSectionEmbedAttributes } from "./generated/embedAttributes";

export type CallToActionSectionEmbedData = CallToActionSectionEmbedAttributes;

export type CallToActionSectionMetaData = MetaData<CallToActionSectionEmbedData, undefined>;
