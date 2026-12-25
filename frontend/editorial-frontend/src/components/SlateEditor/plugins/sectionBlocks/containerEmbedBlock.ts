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
  parseElementAttributes,
} from "@ndla/editor";
import { Node, type ElementType } from "slate";
import { jsx as slatejsx } from "slate-hyperscript";
import { TYPE_NDLA_EMBED } from "../embed/types";
import { defaultVoidEmbedBlock, topLevelBlockNormalizerConfig } from "./voidEmbedBlock";
import { wrapInContainer } from "./wrapInContainer";

export const createContainerEmbedSerializer = <TType extends ElementType>(type: TType) =>
  createSerializer({
    deserialize(el, children) {
      if (el.tagName.toLowerCase() !== TYPE_NDLA_EMBED) return;
      const embedAttributes = parseElementAttributes(Array.from(el.attributes));
      if (embedAttributes.resource !== type) return;
      return slatejsx("element", { type, data: embedAttributes }, children);
    },
    serialize(node, children) {
      if (!isElementOfType(node, type)) return;
      if (!("data" in node) || !node.data) return "<deleteme></deleteme>";
      return createHtmlTag({
        tag: TYPE_NDLA_EMBED,
        data: createDataAttributes(node.data),
        children,
        bailOnEmpty: true,
      });
    },
  });

export const createContainerEmbedPlugin = <TType extends ElementType>(type: TType, childType: ElementType) => {
  const normalizerConfig: NormalizerConfig = {
    ...topLevelBlockNormalizerConfig,
    nodes: {
      allowed: [childType],
      defaultType: childType,
    },
  };
  return createPlugin({
    name: type,
    type,
    normalize: (editor, node, path, logger) => {
      if (!isElementOfType(node, type)) return false;
      return defaultNormalizer(editor, node, path, normalizerConfig, logger);
    },
  });
};

export const createContainerCardPlugin = <TType extends ElementType>(
  type: TType,
  containerType: ElementType,
  titleField = "title",
) =>
  createPlugin({
    name: type,
    type,
    isVoid: true,
    normalize: (editor, node, path, logger) => {
      if (!isElementOfType(node, type) || isElementOfType(Node.parent(editor, path), containerType)) return false;
      logger.log("Card is outside its container, wrapping it in a new one.");
      const data = "data" in node ? (node.data as Record<string, string | undefined> | undefined) : undefined;
      wrapInContainer(editor, path, containerType, data?.[titleField]);
      return true;
    },
  });

export const defaultContainerBlock = (type: ElementType, childType: ElementType) =>
  slatejsx("element", { type, isFirstEdit: true }, slatejsx("element", { type: childType }, { text: "" }));

export { defaultVoidEmbedBlock as defaultContainerCardBlock };
