/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Editor, ElementType, Path } from "slate";
import { jsx as slatejsx } from "slate-hyperscript";

export const wrapInContainer = (editor: Editor, path: Path, containerType: ElementType, title: string = "") =>
  editor.wrapNodes(slatejsx("element", { type: containerType, data: { resource: containerType, title } }), {
    at: path,
  });
