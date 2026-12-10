/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { afterEach, describe, expect, test, vi } from "vitest";
import { getUniversalConfig, isTimedFeatureEnabled } from "../config";

const start = "2026-12-24T00:00:00+01:00";
const end = "2027-01-01T00:00:00+01:00";

describe("isFeatureEnabled", () => {
  test("respects the enabled flag without dates", () => {
    expect(isTimedFeatureEnabled({ enabled: true })).toBe(true);
    expect(isTimedFeatureEnabled({ enabled: false })).toBe(false);
  });

  test("is disabled before start and enabled from start", () => {
    const flag = { enabled: true, start };
    expect(isTimedFeatureEnabled(flag, new Date("2026-12-23T23:59:59+01:00"))).toBe(false);
    expect(isTimedFeatureEnabled(flag, new Date(start))).toBe(true);
  });

  test("is enabled before end and disabled from end", () => {
    const flag = { enabled: true, end };
    expect(isTimedFeatureEnabled(flag, new Date("2026-12-31T23:59:59+01:00"))).toBe(true);
    expect(isTimedFeatureEnabled(flag, new Date(end))).toBe(false);
  });

  test("is only enabled within the window", () => {
    const flag = { enabled: true, start, end };
    expect(isTimedFeatureEnabled(flag, new Date("2026-12-20T12:00:00+01:00"))).toBe(false);
    expect(isTimedFeatureEnabled(flag, new Date("2026-12-27T12:00:00+01:00"))).toBe(true);
    expect(isTimedFeatureEnabled(flag, new Date("2027-01-02T12:00:00+01:00"))).toBe(false);
  });

  test("dates never enable a disabled flag", () => {
    expect(isTimedFeatureEnabled({ enabled: false, start, end }, new Date("2026-12-27T12:00:00+01:00"))).toBe(false);
  });
});

describe("config feature flags", () => {
  afterEach(() => {
    vi.unstubAllEnvs();
    vi.useRealTimers();
  });

  test("are re-evaluated each time they are read", () => {
    vi.stubEnv("ENABLE_DIALOG_API", "true");
    vi.stubEnv("ENABLE_DIALOG_API_START", start);
    vi.stubEnv("ENABLE_DIALOG_API_END", end);
    vi.useFakeTimers();
    const config = getUniversalConfig();

    vi.setSystemTime(new Date("2026-12-20T12:00:00+01:00"));
    expect(config.enableDialogApi).toBe(false);
    vi.setSystemTime(new Date("2026-12-27T12:00:00+01:00"));
    expect(config.enableDialogApi).toBe(true);
    vi.setSystemTime(new Date("2027-01-02T12:00:00+01:00"));
    expect(config.enableDialogApi).toBe(false);
  });

  test("survive spreading as a snapshot of the current value", () => {
    vi.stubEnv("ENABLE_DIALOG_API", "false");
    expect({ ...getUniversalConfig() }.enableDialogApi).toBe(false);
  });
});
