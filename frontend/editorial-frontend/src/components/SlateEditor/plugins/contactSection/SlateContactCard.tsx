/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Portal } from "@ark-ui/react/portal";
import { DialogBody, DialogContent, DialogHeader, DialogRoot, DialogTitle } from "@ndla/primitives";
import { ContactCard } from "@ndla/ui";
import { useTranslation } from "react-i18next";
import type { Editor } from "slate";
import type { RenderElementProps } from "slate-react";
import { DialogCloseButton } from "../../../DialogCloseButton";
import { useEditableElement } from "../../utils/useEditableElement";
import { preventLinkNavigation, SectionBlockButtons, sectionBlockClass } from "../sectionBlocks/SectionBlockButtons";
import { SectionBlockImage } from "../sectionBlocks/SectionBlockImage";
import { ContactCardForm } from "./ContactCardForm";
import type { ContactCardElement } from "./types";

interface Props extends RenderElementProps {
  element: ContactCardElement;
  editor: Editor;
}

export const SlateContactCard = ({ element, editor, attributes, children }: Props) => {
  const { t } = useTranslation();
  const { handleRemove, handleSave, dialogProps } = useEditableElement(element, editor);
  const data = element.data;

  return (
    <DialogRoot size="large" {...dialogProps}>
      <ContactCard
        {...attributes}
        contentEditable={false}
        className={sectionBlockClass}
        onClickCapture={preventLinkNavigation}
        data-testid="slate-contact-card"
        name={data?.name ?? t("contactCardForm.title")}
        jobTitle={data?.jobTitle}
        email={data?.email}
        description={data?.description}
        url={data?.url}
        image={data?.imageId ? <SectionBlockImage imageId={data.imageId} alt={data.alt} /> : undefined}
      >
        <SectionBlockButtons
          editLabel={t("contactCardForm.title")}
          deleteLabel={t("contactCardForm.delete")}
          testId="contact-card"
          onRemove={handleRemove}
        />
        {children}
      </ContactCard>
      <Portal>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t("contactCardForm.title")}</DialogTitle>
            <DialogCloseButton />
          </DialogHeader>
          <DialogBody>
            <ContactCardForm initialData={data} onSave={(newData) => handleSave({ data: newData })} />
          </DialogBody>
        </DialogContent>
      </Portal>
    </DialogRoot>
  );
};
