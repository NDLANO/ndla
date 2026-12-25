/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Portal } from "@ark-ui/react/portal";
import { DialogBody, DialogContent, DialogHeader, DialogRoot, DialogTitle } from "@ndla/primitives";
import { GoalCard } from "@ndla/ui";
import parse from "html-react-parser";
import { useTranslation } from "react-i18next";
import type { Editor } from "slate";
import type { RenderElementProps } from "slate-react";
import { DialogCloseButton } from "../../../DialogCloseButton";
import { useEditableElement } from "../../utils/useEditableElement";
import { preventLinkNavigation, SectionBlockButtons, sectionBlockClass } from "../sectionBlocks/SectionBlockButtons";
import { SectionBlockImage } from "../sectionBlocks/SectionBlockImage";
import { GoalCardForm } from "./GoalCardForm";
import type { GoalCardElement } from "./types";

interface Props extends RenderElementProps {
  element: GoalCardElement;
  editor: Editor;
}

export const SlateGoalCard = ({ element, editor, attributes, children }: Props) => {
  const { t } = useTranslation();
  const { handleRemove, handleSave, dialogProps } = useEditableElement(element, editor);
  const data = element.data;

  return (
    <DialogRoot size="large" {...dialogProps}>
      <GoalCard
        {...attributes}
        inEditor
        className={sectionBlockClass}
        onClickCapture={preventLinkNavigation}
        data-testid="slate-goal-card"
        label={data?.label}
        title={data ? parse(data.title) : t("goalCardForm.title")}
        image={data?.imageId ? <SectionBlockImage imageId={data.imageId} alt={data.alt} /> : undefined}
        link={data?.url ? { url: data.url, text: parse(data.urlText ?? "") } : undefined}
      >
        <SectionBlockButtons
          editLabel={t("goalCardForm.title")}
          deleteLabel={t("goalCardForm.delete")}
          testId="goal-card"
          onRemove={handleRemove}
        />
        {children}
      </GoalCard>
      <Portal>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t("goalCardForm.title")}</DialogTitle>
            <DialogCloseButton />
          </DialogHeader>
          <DialogBody>
            <GoalCardForm initialData={data} onSave={(newData) => handleSave({ data: newData })} />
          </DialogBody>
        </DialogContent>
      </Portal>
    </DialogRoot>
  );
};
