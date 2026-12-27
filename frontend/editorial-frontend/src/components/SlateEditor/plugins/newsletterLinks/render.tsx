/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Editor } from "slate";
import { SlateNewsletterLink } from "./SlateNewsletterLink";
import { SlateNewsletterLinks } from "./SlateNewsletterLinks";
import { NEWSLETTER_LINK_ELEMENT_TYPE, NEWSLETTER_LINKS_ELEMENT_TYPE } from "./types";

export const newsletterLinksRenderer = (editor: Editor) => {
  const { renderElement } = editor;
  editor.renderElement = ({ attributes, children, element }) => {
    if (element.type === NEWSLETTER_LINKS_ELEMENT_TYPE) {
      return (
        <SlateNewsletterLinks editor={editor} element={element} attributes={attributes}>
          {children}
        </SlateNewsletterLinks>
      );
    }
    if (element.type === NEWSLETTER_LINK_ELEMENT_TYPE) {
      return (
        <SlateNewsletterLink editor={editor} element={element} attributes={attributes}>
          {children}
        </SlateNewsletterLink>
      );
    }
    return renderElement?.({ attributes, children, element });
  };
  return editor;
};
