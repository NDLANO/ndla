/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { jsx as slatejsx } from "slate-hyperscript";
import { IMAGE_SLIDER_ELEMENT_TYPE } from "./types";

export const defaultImageSliderBlock = () => slatejsx("element", { type: IMAGE_SLIDER_ELEMENT_TYPE }, [{ text: "" }]);
