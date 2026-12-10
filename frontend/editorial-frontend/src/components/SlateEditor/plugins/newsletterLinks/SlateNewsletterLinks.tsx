/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Portal } from "@ark-ui/react/portal";
import { DialogBody, DialogContent, DialogHeader, DialogRoot, DialogTitle } from "@ndla/primitives";
import { NewsletterLinks } from "@ndla/ui";
import parse from "html-react-parser";
import { useTranslation } from "react-i18next";
import type { Editor } from "slate";
import type { RenderElementProps } from "slate-react";
import { DialogCloseButton } from "../../../DialogCloseButton";
import { useEditableElement } from "../../utils/useEditableElement";
import { AddCardButton } from "../sectionBlocks/AddCardButton";
import { SectionBlockButtons, sectionBlockClass } from "../sectionBlocks/SectionBlockButtons";
import { NewsletterLinksForm } from "./NewsletterLinksForm";
import { NEWSLETTER_LINK_ELEMENT_TYPE, type NewsletterLinksElement } from "./types";

interface Props extends RenderElementProps {
  element: NewsletterLinksElement;
  editor: Editor;
}

export const SlateNewsletterLinks = ({ element, editor, attributes, children }: Props) => {
  const { t } = useTranslation();
  const { handleRemove, handleSave, dialogProps } = useEditableElement(element, editor);
  const data = element.data;

  return (
    <DialogRoot size="large" {...dialogProps}>
      <NewsletterLinks
        {...attributes}
        inEditor
        className={sectionBlockClass}
        data-testid="slate-newsletter-links"
        title={data ? parse(data.title) : t("newsletterLinksForm.title")}
      >
        <SectionBlockButtons
          editLabel={t("newsletterLinksForm.title")}
          deleteLabel={t("newsletterLinksForm.delete")}
          testId="newsletter-links"
          onRemove={handleRemove}
        >
          <AddCardButton
            editor={editor}
            container={element}
            cardType={NEWSLETTER_LINK_ELEMENT_TYPE}
            label={t("newsletterLinksForm.addLink")}
            testId="add-newsletter-link"
          />
        </SectionBlockButtons>
        {children}
      </NewsletterLinks>
      <Portal>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t("newsletterLinksForm.title")}</DialogTitle>
            <DialogCloseButton />
          </DialogHeader>
          <DialogBody>
            <NewsletterLinksForm initialData={data} onSave={(newData) => handleSave({ data: newData })} />
          </DialogBody>
        </DialogContent>
      </Portal>
    </DialogRoot>
  );
};
