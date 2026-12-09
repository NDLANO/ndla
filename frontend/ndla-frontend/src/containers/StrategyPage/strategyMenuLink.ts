/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { toAbout } from "../../routeHelpers";
import { getStrategyContent, STRATEGY_SLUG } from "./strategyContent";

interface MenuLink {
  text: string;
  to: string;
}

const PRECEDING_LINK = toAbout("jobb-hos-oss");

// TODO: Delete this function and file when strategy page is dynamic
export const addStrategyLink = (links: MenuLink[], language: string): MenuLink[] => {
  const to = toAbout(STRATEGY_SLUG);
  if (links.some((link) => link.to === to)) return links;
  const strategyLink = { text: getStrategyContent(language).title, to };
  const index = links.findIndex((link) => link.to === PRECEDING_LINK);
  if (index === -1) return [...links, strategyLink];
  return [...links.slice(0, index + 1), strategyLink, ...links.slice(index + 1)];
};
