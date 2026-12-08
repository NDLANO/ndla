/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { describe, expect, it } from "vitest";
import { buildRobotsTxt } from "../robotsTxt";

const rules = "User-agent: *\nDisallow: /search";

const parseGroups = (robotsTxt: string) =>
  robotsTxt
    .trim()
    .split("\n\n")
    .map((group) => {
      const lines = group.split("\n");
      return {
        userAgents: lines.filter((line) => line.startsWith("User-agent: ")).map((line) => line.slice(12)),
        rules: lines.filter((line) => !line.startsWith("User-agent: ")),
      };
    });

const cardUserAgents = [
  "GPTBot",
  "ChatGPT-User",
  "Google-Extended",
  "anthropic-ai",
  "Claude-Web",
  "ClaudeBot",
  "Applebot-Extended",
  "PerplexityBot",
  "CCBot",
];

describe("buildRobotsTxt", () => {
  const [baseGroup, aiGroup, ...rest] = parseGroups(buildRobotsTxt(rules));

  it("keeps the given rules as the first group", () => {
    expect(buildRobotsTxt(rules).startsWith(`${rules}\n\n`)).toBe(true);
    expect(baseGroup?.userAgents).toEqual(["*"]);
  });

  it("disallows everything for AI crawlers and agents in a single group", () => {
    expect(rest).toHaveLength(0);
    expect(aiGroup?.rules).toEqual(["Disallow: /"]);
    expect(aiGroup?.userAgents).toEqual(expect.arrayContaining([...cardUserAgents, "Claude-User", "Claude-Code"]));
  });

  it("does not block search and link preview crawlers", () => {
    expect(aiGroup?.userAgents).not.toContain("Applebot");
    expect(aiGroup?.userAgents).not.toContain("facebookexternalhit");
    expect(aiGroup?.userAgents.some((userAgent) => /googlebot|bingbot/i.test(userAgent))).toBe(false);
  });
});

describe("buildRobotsTxt with allowForAgents", () => {
  const [, crawlerGroup, agentGroup, ...rest] = parseGroups(
    buildRobotsTxt("User-agent: *\nDisallow: /", { allowForAgents: ["/preview/"] }),
  );
  const crawlers = crawlerGroup?.userAgents ?? [];
  const agents = agentGroup?.userAgents ?? [];

  it("disallows everything for AI crawlers", () => {
    expect(rest).toHaveLength(0);
    expect(crawlerGroup?.rules).toEqual(["Disallow: /"]);
    expect(crawlers).toEqual(
      expect.arrayContaining(["GPTBot", "ClaudeBot", "CCBot", "Google-Extended", "OAI-SearchBot", "meta-webindexer"]),
    );
  });

  it("allows only the given paths for agents acting for a user", () => {
    expect(agentGroup?.rules).toEqual(["Allow: /preview/", "Disallow: /"]);
    expect(agents).toEqual(
      expect.arrayContaining(["ChatGPT-User", "Claude-User", "Perplexity-User", "Google-NotebookLM", "Claude-Code"]),
    );
  });

  it("puts every user agent in only one group", () => {
    const lowerCrawlers = new Set(crawlers.map((userAgent) => userAgent.toLowerCase()));
    expect(agents.filter((userAgent) => lowerCrawlers.has(userAgent.toLowerCase()))).toEqual([]);
  });
});
