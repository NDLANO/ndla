/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { describe, expect, it } from "vitest";
import { allowAiAgents, blockAiRobots } from "../robotsTxt";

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

describe("blockAiRobots", () => {
  const rules = "User-agent: *\nDisallow: /search";
  const robotsTxt = blockAiRobots(rules);
  const [, aiGroup, ...rest] = parseGroups(robotsTxt);
  const userAgents = aiGroup?.userAgents ?? [];

  it("adds a single group after the given rules", () => {
    expect(robotsTxt.startsWith(`${rules}\n\n`)).toBe(true);
    expect(rest).toHaveLength(0);
  });

  it("disallows everything for AI crawlers and agents", () => {
    expect(aiGroup?.rules).toEqual(["Disallow: /"]);
    expect(userAgents).toEqual(
      expect.arrayContaining([
        "GPTBot",
        "ChatGPT-User",
        "Google-Extended",
        "anthropic-ai",
        "Claude-Web",
        "ClaudeBot",
        "Applebot-Extended",
        "PerplexityBot",
        "CCBot",
        "Claude-User",
        "Claude-Code",
      ]),
    );
  });

  it("does not block search and link preview crawlers", () => {
    expect(userAgents).not.toContain("Applebot");
    expect(userAgents).not.toContain("facebookexternalhit");
    expect(userAgents.some((userAgent) => /googlebot|bingbot/i.test(userAgent))).toBe(false);
  });
});

describe("allowAiAgents", () => {
  const rules = "User-agent: *\nDisallow: /";
  const robotsTxt = allowAiAgents(rules, ["/preview/"]);
  const [, agentGroup, ...rest] = parseGroups(robotsTxt);
  const agents = (agentGroup?.userAgents ?? []).map((userAgent) => userAgent.toLowerCase());

  it("adds a single group after the given rules", () => {
    expect(robotsTxt.startsWith(`${rules}\n\n`)).toBe(true);
    expect(rest).toHaveLength(0);
  });

  it("allows only the given paths for agents acting for a user", () => {
    expect(agentGroup?.rules).toEqual(["Allow: /preview/", "Disallow: /"]);
    expect(agents).toEqual(
      expect.arrayContaining(["chatgpt-user", "claude-user", "perplexity-user", "google-notebooklm", "claude-code"]),
    );
  });

  it("leaves AI crawlers to the given rules", () => {
    for (const crawler of ["GPTBot", "ClaudeBot", "CCBot", "OAI-SearchBot", "meta-webindexer", "Meta-ExternalAgent"]) {
      expect(agents).not.toContain(crawler.toLowerCase());
    }
  });
});
