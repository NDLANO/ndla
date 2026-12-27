/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Portal } from "@ark-ui/react/portal";
import { DialogBody, DialogContent, DialogHeader, DialogRoot, DialogTitle } from "@ndla/primitives";
import { ContactSection } from "@ndla/ui";
import parse from "html-react-parser";
import { useTranslation } from "react-i18next";
import type { Editor } from "slate";
import type { RenderElementProps } from "slate-react";
import { DialogCloseButton } from "../../../DialogCloseButton";
import { useEditableElement } from "../../utils/useEditableElement";
import { AddCardButton } from "../sectionBlocks/AddCardButton";
import { SectionBlockButtons, sectionBlockClass } from "../sectionBlocks/SectionBlockButtons";
import { ContactSectionForm } from "./ContactSectionForm";
import { CONTACT_CARD_ELEMENT_TYPE, type ContactSectionElement } from "./types";

interface Props extends RenderElementProps {
  element: ContactSectionElement;
  editor: Editor;
}

export const SlateContactSection = ({ element, editor, attributes, children }: Props) => {
  const { t } = useTranslation();
  const { handleRemove, handleSave, dialogProps } = useEditableElement(element, editor);
  const data = element.data;

  return (
    <DialogRoot size="large" {...dialogProps}>
      <ContactSection
        {...attributes}
        inEditor
        className={sectionBlockClass}
        data-testid="slate-contact-section"
        title={data ? parse(data.title) : t("contactSectionForm.title")}
        description={data?.description ? parse(data.description) : undefined}
        background={data?.background}
      >
        <SectionBlockButtons
          editLabel={t("contactSectionForm.title")}
          deleteLabel={t("contactSectionForm.delete")}
          testId="contact-section"
          onRemove={handleRemove}
        >
          <AddCardButton
            editor={editor}
            container={element}
            cardType={CONTACT_CARD_ELEMENT_TYPE}
            label={t("contactSectionForm.addCard")}
            testId="add-contact-card"
          />
        </SectionBlockButtons>
        {children}
      </ContactSection>
      <Portal>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t("contactSectionForm.title")}</DialogTitle>
            <DialogCloseButton />
          </DialogHeader>
          <DialogBody>
            <ContactSectionForm initialData={data} onSave={(newData) => handleSave({ data: newData })} />
          </DialogBody>
        </DialogContent>
      </Portal>
    </DialogRoot>
  );
};
