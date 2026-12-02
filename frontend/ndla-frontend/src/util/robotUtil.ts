/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import config from "../config";
import type { GQLMyNdlaPersonalDataFragmentFragment } from "../graphqlTypes";

export const getNdlaKiUrl = (user: GQLMyNdlaPersonalDataFragmentFragment | null) => {
  return user ? `${config.ndlaKiUrl}/logg-inn` : config.ndlaKiUrl;
};
