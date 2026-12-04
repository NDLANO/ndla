/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { PARAGRAPH_ELEMENT_TYPE } from "@ndla/editor";
import { jsx as slatejsx } from "slate-hyperscript";
import { BACKGROUND_BLOCK_ELEMENT_TYPE } from "./backgroundBlockTypes";

export const defaultBackgroundBlock = () =>
  slatejsx("element", { type: BACKGROUND_BLOCK_ELEMENT_TYPE, data: { variant: "neutral" } }, [
    slatejsx("element", { type: PARAGRAPH_ELEMENT_TYPE }, [{ text: "" }]),
  ]);
