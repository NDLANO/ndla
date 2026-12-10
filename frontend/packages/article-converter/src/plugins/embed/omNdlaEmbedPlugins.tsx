/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type {
  CallToActionSectionMetaData,
  ContactCardMetaData,
  ContactSectionMetaData,
  GoalCardMetaData,
  GoalsSectionMetaData,
  NewsletterLinkMetaData,
  NewsletterLinksMetaData,
  PageTeaserMetaData,
  QuoteSectionMetaData,
} from "@ndla/types-embed";
import {
  CallToActionSectionEmbed,
  ContactCardEmbed,
  ContactSectionEmbed,
  GoalCardEmbed,
  GoalsSectionEmbed,
  NewsletterLinkEmbed,
  NewsletterLinksEmbed,
  PageTeaserEmbed,
  QuoteSectionEmbed,
} from "@ndla/ui";
import { attributesToProps, type DOMNode, domToReact, type Element } from "html-react-parser";
import type { PluginType } from "../types";

const parseMetaData = <T,>(element: Element): T => {
  const props = attributesToProps(element.attribs);
  return JSON.parse(props["data-json"] as string) as T;
};

const elementChildren = (element: Element) => element.children.filter((child) => child.type === "tag") as DOMNode[];

export const pageTeaserEmbedPlugin: PluginType = (element, opts, transformOpts) => (
  <PageTeaserEmbed embed={parseMetaData<PageTeaserMetaData>(element)} path={transformOpts.path}>
    {domToReact(element.children as DOMNode[], opts)}
  </PageTeaserEmbed>
);

export const goalsSectionEmbedPlugin: PluginType = (element, opts) => (
  <GoalsSectionEmbed embed={parseMetaData<GoalsSectionMetaData>(element)}>
    {domToReact(elementChildren(element), opts)}
  </GoalsSectionEmbed>
);

export const goalCardEmbedPlugin: PluginType = (element, opts, transformOpts) => (
  <GoalCardEmbed embed={parseMetaData<GoalCardMetaData>(element)} path={transformOpts.path}>
    {domToReact(element.children as DOMNode[], opts)}
  </GoalCardEmbed>
);

export const quoteSectionEmbedPlugin: PluginType = (element) => (
  <QuoteSectionEmbed embed={parseMetaData<QuoteSectionMetaData>(element)} />
);

export const callToActionSectionEmbedPlugin: PluginType = (element, _, transformOpts) => (
  <CallToActionSectionEmbed embed={parseMetaData<CallToActionSectionMetaData>(element)} path={transformOpts.path} />
);

export const contactSectionEmbedPlugin: PluginType = (element, opts) => (
  <ContactSectionEmbed embed={parseMetaData<ContactSectionMetaData>(element)}>
    {domToReact(elementChildren(element), opts)}
  </ContactSectionEmbed>
);

export const contactCardEmbedPlugin: PluginType = (element, _, transformOpts) => (
  <ContactCardEmbed embed={parseMetaData<ContactCardMetaData>(element)} path={transformOpts.path} />
);

export const newsletterLinksEmbedPlugin: PluginType = (element, opts) => (
  <NewsletterLinksEmbed embed={parseMetaData<NewsletterLinksMetaData>(element)}>
    {domToReact(elementChildren(element), opts)}
  </NewsletterLinksEmbed>
);

export const newsletterLinkEmbedPlugin: PluginType = (element, _, transformOpts) => (
  <NewsletterLinkEmbed
    embed={parseMetaData<NewsletterLinkMetaData>(element)}
    path={transformOpts.path}
    articleLanguage={transformOpts.articleLanguage}
  />
);
