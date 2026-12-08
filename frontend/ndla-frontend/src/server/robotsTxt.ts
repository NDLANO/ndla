/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { buildRobotsTxt } from "@ndla/shared/server";

export const ndlaRobotsTxt = buildRobotsTxt(`
User-agent: *
# ndla-frontend paths
Disallow: /health/
Disallow: /oembed/
Disallow: /lti/
Disallow: /search
Disallow: /*/search*
Disallow: */article-iframe/*
Disallow: */embed-iframe/*

# Min NDLA
Disallow: *login*
Disallow: *logout*
Disallow: *minndla/

# status.ndla.no
Disallow: /history/
`);

export const disallowAllRobotsTxt = buildRobotsTxt("User-agent: *\nDisallow: /");
