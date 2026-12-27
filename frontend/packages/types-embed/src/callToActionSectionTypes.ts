/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { MetaData } from "./baseTypes";

export interface CallToActionSectionEmbedData {
  resource: "call-to-action-section";
  title: string;
  description?: string;
  icon?: "download" | "mail" | "rss";
  url: string;
  urlText?: string;
}

export type CallToActionSectionMetaData = MetaData<CallToActionSectionEmbedData, undefined>;
