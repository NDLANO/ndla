/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import aiRobots from "@ai-robots-txt/ai.robots.txt/robots.json" with { type: "json" };

// Search and link preview crawlers that ai.robots.txt also lists
const allowedUserAgents = new Set(["applebot", "facebookexternalhit"]);

const agentFunctions = new Set(["AI Assistants", "AI Agents", "AI Coding Agents"]);
// Listed as an assistant, but builds the Meta AI search index
const crawlerOverrides = ["meta-webindexer"];

const aiRobotEntries = Object.entries(aiRobots).filter(
  ([userAgent]) => !allowedUserAgents.has(userAgent.toLowerCase()),
);

const crawlers = new Set([
  ...crawlerOverrides,
  ...aiRobotEntries
    .filter(([, robot]) => !agentFunctions.has(robot.function))
    .map(([userAgent]) => userAgent.toLowerCase()),
]);

const isAgent = (userAgent: string) => !crawlers.has(userAgent.toLowerCase());

const aiUserAgents = aiRobotEntries.map(([userAgent]) => userAgent);
const agentUserAgents = aiUserAgents.filter(isAgent);
const crawlerUserAgents = aiUserAgents.filter((userAgent) => !isAgent(userAgent));

const group = (userAgents: string[], rules: string[]) =>
  [...userAgents.map((userAgent) => `User-agent: ${userAgent}`), ...rules].join("\n");

interface RobotsTxtOptions {
  allowForAgents?: string[];
}

export const buildRobotsTxt = (rules: string, { allowForAgents = [] }: RobotsTxtOptions = {}): string => {
  const aiGroups = allowForAgents.length
    ? [
        group(crawlerUserAgents, ["Disallow: /"]),
        group(agentUserAgents, [...allowForAgents.map((path) => `Allow: ${path}`), "Disallow: /"]),
      ]
    : [group(aiUserAgents, ["Disallow: /"])];
  return `${[rules.trim(), ...aiGroups].join("\n\n")}\n`;
};
