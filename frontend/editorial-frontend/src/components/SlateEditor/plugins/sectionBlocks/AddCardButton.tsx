/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { AddLine } from "@ndla/icons";
import { IconButton } from "@ndla/primitives";
import { type Editor, type Element, type ElementType, Transforms } from "slate";
import { ReactEditor } from "slate-react";
import { defaultVoidEmbedBlock } from "./voidEmbedBlock";

interface Props {
  editor: Editor;
  container: Element;
  cardType: ElementType;
  label: string;
  testId: string;
}

export const AddCardButton = ({ editor, container, cardType, label, testId }: Props) => (
  <IconButton
    size="small"
    variant="secondary"
    aria-label={label}
    title={label}
    data-testid={testId}
    onClick={() => {
      const path = ReactEditor.findPath(editor, container);
      Transforms.insertNodes(editor, defaultVoidEmbedBlock(cardType), { at: path.concat(container.children.length) });
    }}
  >
    <AddLine />
  </IconButton>
);
