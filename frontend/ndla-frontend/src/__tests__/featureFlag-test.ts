/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { describe, expect, test } from "vitest";
import { isFeatureEnabled } from "../config";

const start = "2026-12-24T00:00:00+01:00";
const end = "2027-01-01T00:00:00+01:00";

describe("isFeatureEnabled", () => {
  test("respects the enabled flag without dates", () => {
    expect(isFeatureEnabled({ enabled: true })).toBe(true);
    expect(isFeatureEnabled({ enabled: false })).toBe(false);
  });

  test("is disabled before start and enabled from start", () => {
    const flag = { enabled: true, start };
    expect(isFeatureEnabled(flag, new Date("2026-12-23T23:59:59+01:00"))).toBe(false);
    expect(isFeatureEnabled(flag, new Date(start))).toBe(true);
  });

  test("is enabled before end and disabled from end", () => {
    const flag = { enabled: true, end };
    expect(isFeatureEnabled(flag, new Date("2026-12-31T23:59:59+01:00"))).toBe(true);
    expect(isFeatureEnabled(flag, new Date(end))).toBe(false);
  });

  test("is only enabled within the window", () => {
    const flag = { enabled: true, start, end };
    expect(isFeatureEnabled(flag, new Date("2026-12-20T12:00:00+01:00"))).toBe(false);
    expect(isFeatureEnabled(flag, new Date("2026-12-27T12:00:00+01:00"))).toBe(true);
    expect(isFeatureEnabled(flag, new Date("2027-01-02T12:00:00+01:00"))).toBe(false);
  });

  test("dates never enable a disabled flag", () => {
    expect(isFeatureEnabled({ enabled: false, start, end }, new Date("2026-12-27T12:00:00+01:00"))).toBe(false);
  });
});
