/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { ImageMetaInformationV3DTO } from "@ndla/types-backend/image-api";
import type { MetaData } from "./baseTypes";

export interface GoalsSectionEmbedData {
  resource: "goals-section";
  title: string;
  description?: string;
}

export type GoalsSectionMetaData = MetaData<GoalsSectionEmbedData, undefined>;

export interface GoalCardEmbedData {
  resource: "goal-card";
  title: string;
  label?: string;
  imageId?: string;
  alt?: string;
  url?: string;
  urlText?: string;
}

export interface GoalCardMeta {
  image?: ImageMetaInformationV3DTO;
}

export type GoalCardMetaData = MetaData<GoalCardEmbedData, GoalCardMeta>;
