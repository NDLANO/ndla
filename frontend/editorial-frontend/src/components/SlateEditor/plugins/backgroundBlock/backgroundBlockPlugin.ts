/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { createPlugin, defaultNormalizer, type NormalizerConfig, PARAGRAPH_ELEMENT_TYPE } from "@ndla/editor";
import { Node } from "slate";
import {
  afterOrBeforeTextBlockElement,
  firstTextBlockElement,
  lastTextBlockElement,
} from "../../utils/normalizationHelpers";
import { BACKGROUND_BLOCK_ELEMENT_TYPE, BACKGROUND_BLOCK_PLUGIN } from "./backgroundBlockTypes";
import { isBackgroundBlockElement } from "./queries";

// No `nodes` rule: like a section, the background block accepts any block element as a child.
const config: NormalizerConfig = {
  previous: {
    allowed: afterOrBeforeTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
  next: {
    allowed: afterOrBeforeTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
  firstNode: {
    allowed: firstTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
  lastNode: {
    allowed: lastTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
};

export const backgroundBlockPlugin = createPlugin({
  type: BACKGROUND_BLOCK_ELEMENT_TYPE,
  name: BACKGROUND_BLOCK_PLUGIN,
  normalize: (editor, node, path, logger) => {
    if (!isBackgroundBlockElement(node)) return false;

    for (const [child, childPath] of Node.children(editor, path)) {
      if (Node.isText(child)) {
        logger.log("Background block contains text node, wrapping it in paragraph");
        editor.wrapNodes({ type: PARAGRAPH_ELEMENT_TYPE, children: [] }, { at: childPath });
        return true;
      }
      // A full-width background inside another full-width background makes no sense. Keep the content.
      if (isBackgroundBlockElement(child)) {
        logger.log("Background block contains nested background block, unwrapping it");
        editor.unwrapNodes({ at: childPath });
        return true;
      }
    }

    return defaultNormalizer(editor, node, path, config, logger);
  },
});
