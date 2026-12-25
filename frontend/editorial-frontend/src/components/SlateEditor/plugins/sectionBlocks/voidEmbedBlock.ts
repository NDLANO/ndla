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
  isElementOfType,
  type NormalizerConfig,
  PARAGRAPH_ELEMENT_TYPE,
  parseElementAttributes,
} from "@ndla/editor";
import type { ElementType } from "slate";
import { jsx as slatejsx } from "slate-hyperscript";
import { afterOrBeforeTextBlockElement } from "../../utils/normalizationHelpers";
import { TYPE_NDLA_EMBED } from "../embed/types";

export const topLevelBlockNormalizerConfig: NormalizerConfig = {
  previous: {
    allowed: afterOrBeforeTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
  next: {
    allowed: afterOrBeforeTextBlockElement,
    defaultType: PARAGRAPH_ELEMENT_TYPE,
  },
};

export const createVoidEmbedSerializer = <TType extends ElementType>(type: TType) =>
  createSerializer({
    deserialize(el) {
      if (el.tagName.toLowerCase() !== TYPE_NDLA_EMBED) return;
      const embedAttributes = parseElementAttributes(Array.from(el.attributes));
      if (embedAttributes.resource !== type) return;
      return slatejsx("element", { type, data: embedAttributes }, { text: "" });
    },
    serialize(node) {
      if (!isElementOfType(node, type)) return;
      if (!("data" in node) || !node.data) return "<deleteme></deleteme>";
      return createHtmlTag({ tag: TYPE_NDLA_EMBED, data: createDataAttributes(node.data), bailOnEmpty: true });
    },
  });

export const createVoidEmbedPlugin = <TType extends ElementType>(
  type: TType,
  normalizerConfig: NormalizerConfig = topLevelBlockNormalizerConfig,
) =>
  createPlugin({
    name: type,
    type,
    isVoid: true,
    normalize: (editor, node, path, logger) => {
      if (!isElementOfType(node, type)) return false;
      return defaultNormalizer(editor, node, path, normalizerConfig, logger);
    },
  });

export const defaultVoidEmbedBlock = (type: ElementType) =>
  slatejsx("element", { type, isFirstEdit: true }, { text: "" });
