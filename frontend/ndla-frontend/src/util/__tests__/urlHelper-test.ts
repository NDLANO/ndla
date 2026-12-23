/**
 * Copyright (c) 2019-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { isUuid, isValidContextId, removeTrackingQueryParams } from "../urlHelper";

test("isValidContextId", () => {
  expect(isValidContextId("1022072a8411")).toBe(true);
  expect(isValidContextId("5ad439a5dacb")).toBe(true);
  expect(isValidContextId("_vendor-DAL8SGeP.js")).toBe(false);
  expect(isValidContextId("83ce68bc-19c9-4f2b-8dba-caf401428f21")).toBe(false);
});

test("isUuid", () => {
  expect(isUuid("83ce68bc-19c9-4f2b-8dba-caf401428f21")).toBe(true);
  expect(isUuid("83CE68BC-19C9-4F2B-8DBA-CAF401428F21")).toBe(true);
  expect(isUuid("83ce68bc-19c9-4f2b-8dba-caf401428f21' ORDER BY 1-- -")).toBe(false);
  expect(isUuid("1022072a8411")).toBe(false);
  expect(isUuid("index.php")).toBe(false);
  expect(isUuid("")).toBe(false);
  expect(isUuid(undefined)).toBe(false);
});

test("removeTrackingQueryParams", () => {
  expect(removeTrackingQueryParams("/some/path?fbclid=123&foo=bar")).toBe("/some/path?foo=bar");
  expect(removeTrackingQueryParams("/some/path?gclid=456&foo=bar")).toBe("/some/path?foo=bar");
  expect(removeTrackingQueryParams("/some/path?fbclid=123&gclid=456")).toBe("/some/path");
  expect(removeTrackingQueryParams("/some/path?foo=bar")).toBe("/some/path?foo=bar");
  expect(removeTrackingQueryParams("/some/path")).toBe("/some/path");
  expect(removeTrackingQueryParams("https://ndla.no/some/path?fbclid=123&foo=bar")).toBe(
    "https://ndla.no/some/path?foo=bar",
  );
});
