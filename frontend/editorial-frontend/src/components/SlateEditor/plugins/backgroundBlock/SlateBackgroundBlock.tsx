/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { BrushLine } from "@ndla/icons";
import { IconButton } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { BackgroundBlock, EmbedWrapper } from "@ndla/ui";
import { useTranslation } from "react-i18next";
import { type Editor, Transforms } from "slate";
import { ReactEditor, type RenderElementProps } from "slate-react";
import DeleteButton from "../../../DeleteButton";
import DuplicateButton from "../../../DuplicateButton";
import MoveContentButton from "../../../MoveContentButton";
import { useEditableElement } from "../../utils/useEditableElement";
import { StyledFigureButtons } from "../embed/FigureButtons";
import type { BackgroundBlockElement } from "./backgroundBlockTypes";

const FigureButtons = styled(StyledFigureButtons, {
  base: {
    top: "-xlarge",
    right: "0",
  },
});

// The neutral variant is transparent, so outline it to show the editor where the block is.
const StyledBackgroundBlock = styled(BackgroundBlock, {
  base: {
    "&[data-variant='neutral']": {
      outline: "1px dashed",
      outlineColor: "stroke.default",
    },
  },
});

interface Props extends RenderElementProps {
  editor: Editor;
  element: BackgroundBlockElement;
}

export const SlateBackgroundBlock = ({ element, editor, attributes, children }: Props) => {
  const { t } = useTranslation();
  const variant = element.data?.variant ?? "neutral";
  const nextVariant = variant === "colored" ? "neutral" : "colored";
  const { handleRemove, handleUnwrap, handleDuplicate } = useEditableElement(element, editor);

  const changeVariant = () => {
    Transforms.setNodes(
      editor,
      { data: { ...element.data, variant: nextVariant } },
      { at: ReactEditor.findPath(editor, element) },
    );
  };

  return (
    <EmbedWrapper {...attributes}>
      <FigureButtons contentEditable={false}>
        <IconButton
          onClick={changeVariant}
          variant={variant === "colored" ? "primary" : "secondary"}
          size="small"
          title={t(`backgroundBlockForm.changeVariant.${nextVariant}`)}
          aria-label={t(`backgroundBlockForm.changeVariant.${nextVariant}`)}
        >
          <BrushLine />
        </IconButton>
        <DuplicateButton onClick={handleDuplicate} aria-label={t("form.duplicate")} />
        <MoveContentButton onMouseDown={handleUnwrap} aria-label={t("form.moveContent")} />
        <DeleteButton
          aria-label={t("form.remove")}
          tabIndex={-1}
          data-testid="remove-background-block"
          onMouseDown={handleRemove}
        />
      </FigureButtons>
      {/* The editor has surrounding UI, so the background is kept within the editor's bounds. */}
      <StyledBackgroundBlock variant={variant} bleed={false}>
        {children}
      </StyledBackgroundBlock>
    </EmbedWrapper>
  );
};
