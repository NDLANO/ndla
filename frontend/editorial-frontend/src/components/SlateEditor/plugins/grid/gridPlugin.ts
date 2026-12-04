/**
 * Copyright (c) 2025-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import {
  createDataAttributes,
  createHtmlTag,
  createPlugin,
  createSerializer,
  defaultNormalizer,
  isListItemElement,
  type NormalizerConfig,
  PARAGRAPH_ELEMENT_TYPE,
  parseElementAttributes,
} from "@ndla/editor";
import { isKeyHotkey } from "is-hotkey";
import { Editor, Path, Transforms } from "slate";
import { jsx as slatejsx } from "slate-hyperscript";
import { afterOrBeforeTextBlockElement } from "../../utils/normalizationHelpers";
import { isGridCellElement, isGridElement } from "./queries";
import { GRID_CELL_ELEMENT_TYPE, GRID_ELEMENT_TYPE, GRID_PLUGIN } from "./types";
import { defaultGridCellBlock } from "./utils";

export const gridSerializer = createSerializer({
  deserialize: (el, children) => {
    if (el.tagName.toLowerCase() !== "div" || el.dataset.type !== GRID_ELEMENT_TYPE) return;
    const grid = el as HTMLDivElement;
    const attributes = parseElementAttributes(Array.from(grid.attributes));
    return slatejsx(
      "element",
      {
        type: GRID_ELEMENT_TYPE,
        data: {
          columns: attributes["columns"],
          border: attributes["border"],
          cellPadding: attributes["cellPadding"],
        },
      },
      children,
    );
  },
  serialize: (node, children) => {
    if (!isGridElement(node)) return;
    const data = createDataAttributes({
      type: GRID_ELEMENT_TYPE,
      columns: node.data.columns,
      border: node.data.border,
      cellPadding: node.data.cellPadding,
    });
    return createHtmlTag({ tag: "div", data, children });
  },
});

const normalizerConfig: NormalizerConfig = {
  previous: {
    allowed: afterOrBeforeTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
  next: {
    allowed: afterOrBeforeTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
  nodes: {
    allowed: [GRID_CELL_ELEMENT_TYPE],
    defaultType: GRID_CELL_ELEMENT_TYPE,
  },
};

export const gridPlugin = createPlugin({
  name: GRID_PLUGIN,
  type: GRID_ELEMENT_TYPE,
  shortcuts: {
    onTab: {
      keyCondition: isKeyHotkey("shift?+tab"),
      handler: (editor, event, logger) => {
        if (!editor.selection) return false;
        const [cellEntry] = editor.nodes({
          at: editor.selection.anchor.path,
          match: isGridCellElement,
          mode: "lowest",
        });
        if (!cellEntry) return false;
        // Let lists inside grid cells handle indentation themselves.
        const [listItemEntry] = editor.nodes({ at: editor.selection.anchor.path, match: isListItemElement });
        if (listItemEntry && Path.isDescendant(listItemEntry[1], cellEntry[1])) return false;

        event.preventDefault();
        const cellPath = cellEntry[1];

        if (event.shiftKey) {
          if (!Path.hasPrevious(cellPath)) return true;
          logger.log("Moving to previous grid cell");
          Transforms.select(editor, Editor.end(editor, Path.previous(cellPath)));
          return true;
        }

        const nextPath = Path.next(cellPath);
        if (!Editor.hasPath(editor, nextPath)) {
          logger.log("Tab in last grid cell, inserting new cell");
          Transforms.insertNodes(editor, defaultGridCellBlock(), { at: nextPath });
        } else {
          logger.log("Moving to next grid cell");
        }
        Transforms.select(editor, Editor.start(editor, nextPath));
        return true;
      },
    },
  },
  normalize: (editor, node, path, logger) => {
    if (!isGridElement(node)) return false;

    if (node.data.columns === "2x2") {
      logger.log("Grid has legacy 2x2 columns, converting to 2 columns");
      Transforms.setNodes(editor, { data: { ...node.data, columns: "2" } }, { at: path });
      return true;
    }

    if (node.children.length === 0) {
      logger.log("Grid has no cells, inserting one");
      Transforms.insertNodes(editor, defaultGridCellBlock(), { at: path.concat(0) });
      return true;
    }

    return defaultNormalizer(editor, node, path, normalizerConfig, logger);
  },
});
