/**
 * Copyright (c) 2023-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Portal } from "@ark-ui/react/portal";
import { AddLine, PencilFill } from "@ndla/icons";
import {
  DialogBody,
  DialogContent,
  DialogHeader,
  DialogRoot,
  DialogTitle,
  DialogTrigger,
  IconButton,
} from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { EmbedWrapper, Grid } from "@ndla/ui";
import { useTranslation } from "react-i18next";
import { type Editor, Transforms } from "slate";
import { ReactEditor, type RenderElementProps } from "slate-react";
import DeleteButton from "../../../DeleteButton";
import { DialogCloseButton } from "../../../DialogCloseButton";
import { useEditableElement } from "../../utils/useEditableElement";
import { GridProvider } from "./GridContext";
import GridForm from "./GridForm";
import type { GridElement } from "./types";
import { defaultGridCellBlock } from "./utils";

interface Props extends RenderElementProps {
  element: GridElement;
  editor: Editor;
}

const ButtonContainer = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    position: "absolute",
    right: "-xlarge",
    gap: "3xsmall",
  },
});

export const SlateGrid = ({ element, editor, children, attributes }: Props) => {
  const { t } = useTranslation();
  const { handleRemove, handleSave, handleEditingChange, dialogProps } = useEditableElement(element, editor);

  const onSave = (data: GridElement["data"]) => {
    const missingCells = Number(data.columns) - element.children.length;
    if (missingCells > 0) {
      const path = ReactEditor.findPath(editor, element);
      Transforms.insertNodes(
        editor,
        Array.from({ length: missingCells }, () => defaultGridCellBlock()),
        { at: path.concat(element.children.length) },
      );
    }
    handleSave({ data });
  };

  const onAddCell = () => {
    const path = ReactEditor.findPath(editor, element);
    const newCellPath = path.concat(element.children.length);
    Transforms.insertNodes(editor, defaultGridCellBlock(), { at: newCellPath });
    Transforms.select(editor, editor.start(newCellPath));
    ReactEditor.focus(editor);
  };

  return (
    <DialogRoot size="small" {...dialogProps}>
      <EmbedWrapper>
        <ButtonContainer>
          <DeleteButton aria-label={t("delete")} data-testid="remove-grid" onClick={handleRemove} />
          <IconButton
            variant="tertiary"
            onMouseDown={(e) => e.preventDefault()}
            onClick={onAddCell}
            aria-label={t("gridCellForm.add")}
            title={t("gridCellForm.add")}
            data-testid="add-grid-cell-button"
            size="small"
          >
            <AddLine />
          </IconButton>
          <DialogTrigger asChild>
            <IconButton
              variant="tertiary"
              onMouseDown={(e) => e.preventDefault()}
              aria-label={t("gridForm.title")}
              data-testid="edit-grid-button"
              size="small"
            >
              <PencilFill />
            </IconButton>
          </DialogTrigger>
          <Portal>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>{t("gridForm.title")}</DialogTitle>
                <DialogCloseButton />
              </DialogHeader>
              <DialogBody>
                <GridForm onCancel={() => handleEditingChange(false)} initialData={element.data} onSave={onSave} />
              </DialogBody>
            </DialogContent>
          </Portal>
        </ButtonContainer>
        <GridProvider value={true}>
          <Grid border={element.data.border} columns={element.data.columns} {...attributes}>
            {children}
          </Grid>
        </GridProvider>
      </EmbedWrapper>
    </DialogRoot>
  );
};
