/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { PageTeaserMetaData } from "@ndla/types-embed";
import { PageTeaserEmbed } from "@ndla/ui";
import { attributesToProps, type DOMNode, domToReact, type Element } from "html-react-parser";
import type { PluginType } from "../types";

const parseMetaData = <T,>(element: Element): T => {
  const props = attributesToProps(element.attribs);
  return JSON.parse(props["data-json"] as string) as T;
};

export const pageTeaserEmbedPlugin: PluginType = (element, opts, transformOpts) => (
  <PageTeaserEmbed embed={parseMetaData<PageTeaserMetaData>(element)} path={transformOpts.path}>
    {domToReact(element.children as DOMNode[], opts)}
  </PageTeaserEmbed>
);
