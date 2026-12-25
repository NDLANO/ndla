/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Point, Range, type Editor, type Path } from "slate";

export const isAtListItemStart = (editor: Editor, listItemPath: Path): boolean => {
  if (!editor.selection || !Range.isCollapsed(editor.selection)) return false;
  const anchor = editor.selection.anchor;
  const firstChildStart = editor.start(listItemPath.concat(0));
  if (Point.equals(anchor, firstChildStart)) return true;
  // Also check the point before anchor to handle the case where the cursor is inside an
  // inline element (e.g. a span) at offset 0 rather than in the empty text before it.
  const pointBefore = editor.before(anchor);
  if (!pointBefore || !Point.equals(pointBefore, firstChildStart)) return false;
  return editor.string({ anchor: firstChildStart, focus: anchor }) === "";
};
