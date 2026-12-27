/**
 * Copyright (c) 2026-present, NDLA.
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
  isAtListItemStart,
  isListElement,
  isListItemElement,
  isParagraphElement,
  LIST_ELEMENT_TYPE,
  LIST_ITEM_ELEMENT_TYPE,
  type NormalizerConfig,
  PARAGRAPH_ELEMENT_TYPE,
  parseElementAttributes,
  type ShortcutHandler,
} from "@ndla/editor";
import { isKeyHotkey } from "is-hotkey";
import { Node, Path } from "slate";
import { jsx as slatejsx } from "slate-hyperscript";
import { afterOrBeforeTextBlockElement } from "../../utils/normalizationHelpers";
import { TYPE_NDLA_EMBED } from "../embed/types";
import { wrapInContainer } from "../sectionBlocks/wrapInContainer";
import { isGoalCardElement, isGoalsSectionElement } from "./queries";
import { GOAL_CARD_ELEMENT_TYPE, GOAL_CARD_PLUGIN, GOALS_SECTION_ELEMENT_TYPE, GOALS_SECTION_PLUGIN } from "./types";
import { defaultBulletedList } from "./utils";

export const goalsSectionSerializer = createSerializer({
  deserialize(el, children) {
    if (el.tagName.toLowerCase() !== TYPE_NDLA_EMBED) return;
    const embedAttributes = parseElementAttributes(Array.from(el.attributes));
    if (embedAttributes.resource === GOALS_SECTION_ELEMENT_TYPE) {
      return slatejsx("element", { type: GOALS_SECTION_ELEMENT_TYPE, data: embedAttributes }, children);
    }
    if (embedAttributes.resource === GOAL_CARD_ELEMENT_TYPE) {
      return slatejsx("element", { type: GOAL_CARD_ELEMENT_TYPE, data: embedAttributes }, children);
    }
    return;
  },
  serialize(node, children) {
    if (!isGoalsSectionElement(node) && !isGoalCardElement(node)) return;
    if (!node.data) return "<deleteme></deleteme>";
    const data = createDataAttributes(node.data);
    return createHtmlTag({ tag: TYPE_NDLA_EMBED, data, children, bailOnEmpty: true });
  },
});

const sectionNormalizerConfig: NormalizerConfig = {
  previous: {
    allowed: afterOrBeforeTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
  next: {
    allowed: afterOrBeforeTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
  nodes: {
    allowed: [GOAL_CARD_ELEMENT_TYPE],
    defaultType: GOAL_CARD_ELEMENT_TYPE,
  },
};

const cardNormalizerConfig: NormalizerConfig = {
  nodes: {
    allowed: [LIST_ELEMENT_TYPE],
    defaultType: LIST_ELEMENT_TYPE,
  },
};

export const goalsSectionPlugin = createPlugin({
  name: GOALS_SECTION_PLUGIN,
  type: GOALS_SECTION_ELEMENT_TYPE,
  normalize: (editor, node, path, logger) => {
    if (!isGoalsSectionElement(node)) return false;
    return defaultNormalizer(editor, node, path, sectionNormalizerConfig, logger);
  },
});

// The list plugin lifts the bullet out of the list, but the goal card normalizer would put it right back.
const goalCardOnBackspace: ShortcutHandler = (editor, event, logger) => {
  const [, itemPath] = editor.above({ match: isListItemElement, mode: "lowest" }) ?? [];
  if (!itemPath || !isGoalCardElement(Node.parent(editor, Path.parent(itemPath)))) return false;
  if (!isAtListItemStart(editor, itemPath)) return false;
  event.preventDefault();
  if (Path.hasPrevious(itemPath)) {
    logger.log("Backspace at start of bullet point in goal card, merging it with the previous one.");
    editor.withoutNormalizing(() => {
      const firstChildRef = editor.pathRef(itemPath.concat(0));
      editor.mergeNodes({ at: itemPath });
      const firstChildPath = firstChildRef.unref();
      if (!firstChildPath || !Path.hasPrevious(firstChildPath)) return;
      const previousPath = Path.previous(firstChildPath);
      if ([previousPath, firstChildPath].every((path) => isParagraphElement(Node.get(editor, path)))) {
        editor.mergeNodes({ at: firstChildPath });
      }
    });
  }
  return true;
};

export const goalCardPlugin = createPlugin({
  name: GOAL_CARD_PLUGIN,
  type: GOAL_CARD_ELEMENT_TYPE,
  shortcuts: {
    bulletPointDeletion: { keyCondition: isKeyHotkey("backspace"), handler: goalCardOnBackspace },
  },
  normalize: (editor, node, path, logger) => {
    if (!isGoalCardElement(node)) return false;
    if (!isGoalsSectionElement(Node.parent(editor, path))) {
      logger.log("Goal card is outside a goals section, wrapping it in a new one.");
      wrapInContainer(editor, path, GOALS_SECTION_ELEMENT_TYPE, node.data?.title);
      return true;
    }
    // A goal card only holds bullet points, so everything in it ends up in one bulleted list.
    if (!node.children.length) {
      logger.log("Goal card is empty, inserting a bulleted list.");
      editor.insertNodes(defaultBulletedList(), { at: path.concat(0) });
      return true;
    }
    for (const [index, child] of node.children.entries()) {
      const childPath = path.concat(index);
      if (isListElement(child)) {
        if (child.listType === "bulleted-list") continue;
        logger.log("Goal card list is not bulleted, converting it.");
        editor.setNodes({ listType: "bulleted-list" }, { at: childPath });
        return true;
      }
      logger.log("Goal card content is not in a bulleted list, wrapping it in one.");
      editor.withoutNormalizing(() => {
        if (Node.isText(child)) {
          editor.wrapNodes(slatejsx("element", { type: PARAGRAPH_ELEMENT_TYPE }), { at: childPath });
        }
        editor.wrapNodes(slatejsx("element", { type: LIST_ITEM_ELEMENT_TYPE }), { at: childPath });
        editor.wrapNodes(slatejsx("element", { type: LIST_ELEMENT_TYPE, listType: "bulleted-list", data: {} }), {
          at: childPath,
        });
      });
      return true;
    }
    return defaultNormalizer(editor, node, path, cardNormalizerConfig, logger);
  },
});
