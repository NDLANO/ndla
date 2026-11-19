/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { ImageMetaInformationV3DTO } from "@ndla/types-backend/image-api";
import type { MetaData } from "./baseTypes";
import type { GoalCardEmbedAttributes, GoalsSectionEmbedAttributes } from "./generated/embedAttributes";

export type GoalsSectionEmbedData = GoalsSectionEmbedAttributes;

export type GoalsSectionMetaData = MetaData<GoalsSectionEmbedData, undefined>;

export type GoalCardEmbedData = GoalCardEmbedAttributes;

export interface GoalCardMeta {
  image?: ImageMetaInformationV3DTO;
}

export type GoalCardMetaData = MetaData<GoalCardEmbedData, GoalCardMeta>;
