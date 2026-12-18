/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { AsyncLocalStorage } from "node:async_hooks";

/** The licenses the helpers below have put into the current tool result. Every license reaches a result through them. */
const printedLicenses = new AsyncLocalStorage<Set<string>>();

const notePrinted = (license: string | undefined | null): void => {
  if (license) printedLicenses.getStore()?.add(license);
};

/** Runs `render` and returns, next to its result, every license it printed. */
export const collectLicenses = async <T>(render: () => Promise<T>): Promise<{ result: T; licenses: string[] }> => {
  const licenses = new Set<string>();
  const result = await printedLicenses.run(licenses, render);
  return { result, licenses: [...licenses] };
};

const listing = (items: string[]): string =>
  items.length > 1 ? `${items.slice(0, -1).join(", ")} and ${items.at(-1)}` : (items[0] ?? "");

const hasPart = (license: string, part: string): boolean => license.toUpperCase().split("-").includes(part);

/** Tells the agent which licenses a result contains and that it must state them when it uses the content. */
export const licenseReminder = (licenses: string[]): string => {
  const restrictions = [
    licenses.some((l) => hasPart(l, "NC")) ? "NC means no commercial use" : undefined,
    licenses.some((l) => hasPart(l, "ND")) ? "ND means no adaptations" : undefined,
    licenses.some((l) => l.toUpperCase() === "COPYRIGHTED")
      ? "COPYRIGHTED material may not be reused without the rightsholder's permission"
      : undefined,
  ].filter(Boolean);
  return [
    `License notice: this result contains content licensed ${listing(licenses)}.`,
    "Be explicit about licenses: whenever you quote, summarise, adapt or otherwise use any of it, tell the user which license applies to each part you use, including embedded media, credit the creators and rightsholders listed with it, and link to its source.",
    restrictions.length ? `${restrictions.join("; ")}.` : undefined,
  ]
    .filter(Boolean)
    .join(" ");
};

interface Author {
  name: string;
  type?: string;
}

export interface CopyrightLike {
  license?: { license: string; url?: string | null } | null;
  origin?: string | null;
  creators?: Author[];
  processors?: Author[];
  rightsholders?: Author[];
}

const uniqueNames = (authors: Author[] | undefined): string[] => [
  ...new Set((authors ?? []).map((a) => a.name.trim()).filter(Boolean)),
];

export const formatLicense = (license: string | undefined | null, url?: string | null): string | undefined => {
  if (!license) return undefined;
  notePrinted(license);
  return url ? `${license} (${url})` : license;
};

interface CreditOptions {
  copyright?: CopyrightLike | null;
  license?: string | null;
  source?: string;
}

/** A single attribution line, e.g. `License: CC-BY-SA-4.0 · Creators: A, B · Source: https://ndla.no/...` */
export const creditLine = ({ copyright, license, source }: CreditOptions): string => {
  const parts: string[] = [];
  const licenseText = formatLicense(copyright?.license?.license ?? license, copyright?.license?.url);
  if (licenseText) parts.push(`License: ${licenseText}`);
  const creators = uniqueNames(copyright?.creators);
  if (creators.length) parts.push(`Creators: ${creators.join(", ")}`);
  const rightsholders = uniqueNames(copyright?.rightsholders);
  if (rightsholders.length) parts.push(`Rightsholders: ${rightsholders.join(", ")}`);
  if (source) parts.push(`Source: ${source}`);
  return parts.join(" · ");
};

/** Short credit for media inside an article, e.g. `CC-BY-NC-4.0, Johner Images, NTB` */
export const shortCredit = (copyright?: CopyrightLike | null, license?: string | null): string => {
  const names = uniqueNames([...(copyright?.creators ?? []), ...(copyright?.rightsholders ?? [])]);
  const licenseCode = copyright?.license?.license ?? license;
  notePrinted(licenseCode);
  return [licenseCode, ...names].filter(Boolean).join(", ");
};
