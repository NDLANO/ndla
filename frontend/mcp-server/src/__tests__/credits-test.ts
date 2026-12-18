/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { expect, test } from "vitest";
import { collectLicenses, creditLine, formatLicense, licenseReminder, shortCredit } from "../format/credits";

const copyright = {
  license: { license: "CC-BY-NC-4.0", url: "https://creativecommons.org/licenses/by-nc/4.0/" },
  creators: [
    { type: "writer", name: "Kari" },
    { type: "photographer", name: "Kari" },
    { type: "writer", name: " Ola " },
  ],
  rightsholders: [{ type: "supplier", name: "NTB" }],
};

test("creditLine includes license, unique creators, rightsholders and source", () => {
  expect(creditLine({ copyright, source: "https://ndla.no/article/1" })).toBe(
    "License: CC-BY-NC-4.0 (https://creativecommons.org/licenses/by-nc/4.0/) · Creators: Kari, Ola · Rightsholders: NTB · Source: https://ndla.no/article/1",
  );
});

test("creditLine falls back to a bare license code", () => {
  expect(creditLine({ license: "COPYRIGHTED" })).toBe("License: COPYRIGHTED");
});

test("shortCredit lists license and all names once", () => {
  expect(shortCredit(copyright)).toBe("CC-BY-NC-4.0, Kari, Ola, NTB");
});

test("collectLicenses records every license the helpers print, once, and only inside its call", async () => {
  formatLicense("CC0-1.0");
  const { result, licenses } = await collectLicenses(async () => {
    const line = creditLine({ copyright, source: "https://ndla.no/article/1" });
    await Promise.all([
      Promise.resolve().then(() => shortCredit(undefined, "COPYRIGHTED")),
      Promise.resolve().then(() => formatLicense("CC-BY-NC-4.0")),
    ]);
    return line;
  });
  expect(result).toContain("License: CC-BY-NC-4.0");
  expect(licenses).toEqual(["CC-BY-NC-4.0", "COPYRIGHTED"]);
});

test("collectLicenses keeps concurrent calls apart", async () => {
  const [slow, fast] = await Promise.all([
    collectLicenses(async () => {
      await new Promise((resolve) => setTimeout(resolve, 5));
      return formatLicense("CC-BY-4.0");
    }),
    collectLicenses(async () => formatLicense("COPYRIGHTED")),
  ]);
  expect(slow.licenses).toEqual(["CC-BY-4.0"]);
  expect(fast.licenses).toEqual(["COPYRIGHTED"]);
});

test("licenseReminder names the licenses and explains only the restrictions that apply", () => {
  const open = licenseReminder(["CC-BY-SA-4.0"]);
  expect(open).toContain("this result contains content licensed CC-BY-SA-4.0.");
  expect(open).toContain("tell the user which license applies to each part you use");
  expect(open).not.toMatch(/NC means|ND means|COPYRIGHTED material/);

  expect(licenseReminder(["CC-BY-SA-4.0", "CC-BY-NC-ND-4.0", "COPYRIGHTED"])).toContain(
    "content licensed CC-BY-SA-4.0, CC-BY-NC-ND-4.0 and COPYRIGHTED. Be explicit about licenses",
  );
  expect(licenseReminder(["CC-BY-NC-ND-4.0", "COPYRIGHTED"])).toMatch(
    /NC means no commercial use; ND means no adaptations; COPYRIGHTED material may not be reused without the rightsholder's permission\.$/,
  );
});
