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
  isListElement,
  LIST_ELEMENT_TYPE,
  LIST_ITEM_ELEMENT_TYPE,
  type NormalizerConfig,
  PARAGRAPH_ELEMENT_TYPE,
  parseElementAttributes,
} from "@ndla/editor";
import { Node } from "slate";
import { jsx as slatejsx } from "slate-hyperscript";
import { afterOrBeforeTextBlockElement } from "../../utils/normalizationHelpers";
import { TYPE_NDLA_EMBED } from "../embed/types";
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
  parent: {
    allowed: [GOALS_SECTION_ELEMENT_TYPE],
    defaultType: GOALS_SECTION_ELEMENT_TYPE,
  },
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

export const goalCardPlugin = createPlugin({
  name: GOAL_CARD_PLUGIN,
  type: GOAL_CARD_ELEMENT_TYPE,
  normalize: (editor, node, path, logger) => {
    if (!isGoalCardElement(node)) return false;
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
