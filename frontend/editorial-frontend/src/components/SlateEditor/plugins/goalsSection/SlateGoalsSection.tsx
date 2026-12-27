/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Portal } from "@ark-ui/react/portal";
import { AddLine } from "@ndla/icons";
import { DialogBody, DialogContent, DialogHeader, DialogRoot, DialogTitle, IconButton } from "@ndla/primitives";
import { GoalsSection } from "@ndla/ui";
import parse from "html-react-parser";
import { useTranslation } from "react-i18next";
import { type Editor, Transforms } from "slate";
import { ReactEditor, type RenderElementProps } from "slate-react";
import { DialogCloseButton } from "../../../DialogCloseButton";
import { useEditableElement } from "../../utils/useEditableElement";
import { SectionBlockButtons, sectionBlockClass } from "../sectionBlocks/SectionBlockButtons";
import { GoalsSectionForm } from "./GoalsSectionForm";
import type { GoalsSectionElement } from "./types";
import { defaultGoalCardBlock } from "./utils";

interface Props extends RenderElementProps {
  element: GoalsSectionElement;
  editor: Editor;
}

export const SlateGoalsSection = ({ element, editor, attributes, children }: Props) => {
  const { t } = useTranslation();
  const { handleRemove, handleSave, dialogProps } = useEditableElement(element, editor);
  const data = element.data;

  const addCard = () => {
    const path = ReactEditor.findPath(editor, element);
    Transforms.insertNodes(editor, defaultGoalCardBlock(), { at: path.concat(element.children.length) });
  };

  return (
    <DialogRoot size="large" {...dialogProps}>
      <GoalsSection
        {...attributes}
        inEditor
        className={sectionBlockClass}
        data-testid="slate-goals-section"
        title={data ? parse(data.title) : t("goalsSectionForm.title")}
        description={data?.description ? parse(data.description) : undefined}
      >
        <SectionBlockButtons
          editLabel={t("goalsSectionForm.title")}
          deleteLabel={t("goalsSectionForm.delete")}
          testId="goals-section"
          onRemove={handleRemove}
        >
          <IconButton
            size="small"
            variant="secondary"
            aria-label={t("goalsSectionForm.addCard")}
            title={t("goalsSectionForm.addCard")}
            data-testid="add-goal-card"
            onClick={addCard}
          >
            <AddLine />
          </IconButton>
        </SectionBlockButtons>
        {children}
      </GoalsSection>
      <Portal>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t("goalsSectionForm.title")}</DialogTitle>
            <DialogCloseButton />
          </DialogHeader>
          <DialogBody>
            <GoalsSectionForm initialData={data} onSave={(newData) => handleSave({ data: newData })} />
          </DialogBody>
        </DialogContent>
      </Portal>
    </DialogRoot>
  );
};
