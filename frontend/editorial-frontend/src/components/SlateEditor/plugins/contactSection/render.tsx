/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { Editor } from "slate";
import { SlateContactCard } from "./SlateContactCard";
import { SlateContactSection } from "./SlateContactSection";
import { CONTACT_CARD_ELEMENT_TYPE, CONTACT_SECTION_ELEMENT_TYPE } from "./types";

export const contactSectionRenderer = (editor: Editor) => {
  const { renderElement } = editor;
  editor.renderElement = ({ attributes, children, element }) => {
    if (element.type === CONTACT_SECTION_ELEMENT_TYPE) {
      return (
        <SlateContactSection editor={editor} element={element} attributes={attributes}>
          {children}
        </SlateContactSection>
      );
    }
    if (element.type === CONTACT_CARD_ELEMENT_TYPE) {
      return (
        <SlateContactCard editor={editor} element={element} attributes={attributes}>
          {children}
        </SlateContactCard>
      );
    }
    return renderElement?.({ attributes, children, element });
  };
  return editor;
};
