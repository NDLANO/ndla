/**
 * Copyright (c) 2024-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import config from "../../../config";

export const sharedLearningpathLink = (id: number, language?: string) => {
  const languageParam = language ? `/${language}` : "";
  return `${config.ndlaFrontendDomain}${languageParam}/learningpaths/${id}`;
};

export const copyLearningpathSharingLink = (id: number, language?: string) =>
  window.navigator.clipboard.writeText(sharedLearningpathLink(id, language));

export const LEARNINGPATH_SHARED = "UNLISTED";
export const LEARNINGPATH_PRIVATE = "PRIVATE";

export const LEARNINGPATH_SORT_LAST_ADDED = "-created";
export const LEARNINGPATH_SORT_FIRST_ADDED = "created";

export type LearningpathSort = typeof LEARNINGPATH_SORT_LAST_ADDED | typeof LEARNINGPATH_SORT_FIRST_ADDED;

export const parseLearningpathSort = (value: string | null): LearningpathSort =>
  value === LEARNINGPATH_SORT_FIRST_ADDED ? LEARNINGPATH_SORT_FIRST_ADDED : LEARNINGPATH_SORT_LAST_ADDED;

export const learningpathListItemId = (id: number) => `learningpath-${id}`;
export const learningpathStepEditButtonId = (id: number) => `edit-button-${id}`;
export const learningpathStepCloseButtonId = (id: number) => `close-button-${id}`;
