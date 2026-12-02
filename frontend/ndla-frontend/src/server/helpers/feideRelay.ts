/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { createHmac, randomBytes, timingSafeEqual } from "node:crypto";

// Feide does not allow wildcard redirect uris, so PR previews use the master deployment's registered callback,
// which forwards the authorization response back to the preview named in the signed state.
export const FEIDE_RELAY_ORIGIN = "https://ndla-frontend-master.vercel.app";

const PREVIEW_HOST = /^ndla-frontend-\d+\.vercel\.app$/;
const SEPARATOR = "~";
const MAX_AGE_MS = 10 * 60 * 1000;

const getSecret = () => (process.env.IS_VERCEL === "true" ? process.env.FEIDE_RELAY_SECRET : undefined);

const sign = (secret: string, payload: string) =>
  createHmac("sha256", secret).update(`feide-relay:${payload}`).digest("base64url");

export const usesFeideRelay = (hostname: string) => !!getSecret() && PREVIEW_HOST.test(hostname);

export const createFeideRelayState = (hostname: string) => {
  const secret = getSecret();
  if (!secret) throw new Error("Cannot create a Feide relay state without a secret");
  const payload = [hostname, Date.now(), randomBytes(32).toString("base64url")].join(SEPARATOR);
  return [payload, sign(secret, payload)].join(SEPARATOR);
};

export const getFeideRelayTarget = (state: string): string | undefined => {
  const secret = getSecret();
  const [hostname, issuedAt, random, signature, ...rest] = state.split(SEPARATOR);
  if (!secret || !hostname || !issuedAt || !random || !signature || rest.length || !PREVIEW_HOST.test(hostname)) {
    return undefined;
  }
  const age = Date.now() - Number(issuedAt);
  if (Number.isNaN(age) || age < 0 || age > MAX_AGE_MS) return undefined;
  const expected = Buffer.from(sign(secret, [hostname, issuedAt, random].join(SEPARATOR)));
  const actual = Buffer.from(signature);
  return actual.length === expected.length && timingSafeEqual(actual, expected) ? hostname : undefined;
};
