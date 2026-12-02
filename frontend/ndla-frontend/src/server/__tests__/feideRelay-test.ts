/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { createFeideRelayState, getFeideRelayTarget, usesFeideRelay } from "../helpers/feideRelay";

const PREVIEW = "ndla-frontend-123.vercel.app";

beforeEach(() => {
  vi.stubEnv("IS_VERCEL", "true");
  vi.stubEnv("FEIDE_RELAY_SECRET", "secret");
});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.useRealTimers();
});

test("only preview deployments on Vercel use the relay", () => {
  expect(usesFeideRelay(PREVIEW)).toBe(true);
  expect(usesFeideRelay("ndla-frontend-master.vercel.app")).toBe(false);
  expect(usesFeideRelay("ndla.no")).toBe(false);

  vi.stubEnv("IS_VERCEL", "false");
  expect(usesFeideRelay(PREVIEW)).toBe(false);

  vi.stubEnv("IS_VERCEL", "true");
  vi.stubEnv("FEIDE_RELAY_SECRET", "");
  expect(usesFeideRelay(PREVIEW)).toBe(false);
});

test("a signed state resolves to the preview that created it", () => {
  const state = createFeideRelayState(PREVIEW);
  expect(getFeideRelayTarget(state)).toBe(PREVIEW);
  expect(createFeideRelayState(PREVIEW)).not.toBe(state);
});

test("a state with a swapped host or timestamp is rejected", () => {
  vi.useFakeTimers();
  const state = createFeideRelayState(PREVIEW);
  expect(getFeideRelayTarget(state.replace(PREVIEW, "ndla-frontend-456.vercel.app"))).toBeUndefined();
  expect(getFeideRelayTarget(state.replace(`~${Date.now()}~`, `~${Date.now() + 1}~`))).toBeUndefined();
});

test("a state expires after ten minutes", () => {
  vi.useFakeTimers();
  const state = createFeideRelayState(PREVIEW);
  vi.advanceTimersByTime(10 * 60 * 1000);
  expect(getFeideRelayTarget(state)).toBe(PREVIEW);
  vi.advanceTimersByTime(1);
  expect(getFeideRelayTarget(state)).toBeUndefined();
});

test("a state issued in the future is rejected", () => {
  vi.useFakeTimers();
  const now = Date.now();
  vi.setSystemTime(now + 1);
  const state = createFeideRelayState(PREVIEW);
  vi.setSystemTime(now);
  expect(getFeideRelayTarget(state)).toBeUndefined();
});

test("a state signed with another secret is rejected", () => {
  vi.stubEnv("FEIDE_RELAY_SECRET", "another-secret");
  const state = createFeideRelayState(PREVIEW);
  vi.stubEnv("FEIDE_RELAY_SECRET", "secret");
  expect(getFeideRelayTarget(state)).toBeUndefined();
});

test("states that are not relay states are ignored", () => {
  expect(getFeideRelayTarget("aRegularRandomState")).toBeUndefined();
  expect(getFeideRelayTarget(`${PREVIEW}~${Date.now()}~random~signature`)).toBeUndefined();
  expect(getFeideRelayTarget(`${createFeideRelayState(PREVIEW)}~extra`)).toBeUndefined();
});

test("hosts that are not previews are never relayed to, even when signed", () => {
  const state = createFeideRelayState("evil.vercel.app");
  expect(getFeideRelayTarget(state)).toBeUndefined();
});
