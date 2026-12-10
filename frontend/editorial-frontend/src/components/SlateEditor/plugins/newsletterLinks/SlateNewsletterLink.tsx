/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Portal } from "@ark-ui/react/portal";
import { DialogBody, DialogContent, DialogHeader, DialogRoot, DialogTitle } from "@ndla/primitives";
import { NewsletterLink } from "@ndla/ui";
import parse from "html-react-parser";
import { useTranslation } from "react-i18next";
import type { Editor } from "slate";
import type { RenderElementProps } from "slate-react";
import { DialogCloseButton } from "../../../DialogCloseButton";
import { useEditableElement } from "../../utils/useEditableElement";
import { preventLinkNavigation, SectionBlockButtons, sectionBlockClass } from "../sectionBlocks/SectionBlockButtons";
import { NewsletterLinkForm } from "./NewsletterLinkForm";
import type { NewsletterLinkElement } from "./types";

interface Props extends RenderElementProps {
  element: NewsletterLinkElement;
  editor: Editor;
}

export const SlateNewsletterLink = ({ element, editor, attributes, children }: Props) => {
  const { t } = useTranslation();
  const { handleRemove, handleSave, dialogProps } = useEditableElement(element, editor);
  const data = element.data;

  return (
    <DialogRoot size="large" {...dialogProps}>
      <NewsletterLink
        {...attributes}
        contentEditable={false}
        className={sectionBlockClass}
        onClickCapture={preventLinkNavigation}
        data-testid="slate-newsletter-link"
        title={data ? parse(data.title) : t("newsletterLinkForm.title")}
        url={data?.url ?? ""}
        date={data?.date}
        description={data?.description}
      >
        <SectionBlockButtons
          editLabel={t("newsletterLinkForm.title")}
          deleteLabel={t("newsletterLinkForm.delete")}
          testId="newsletter-link"
          onRemove={handleRemove}
        />
        {children}
      </NewsletterLink>
      <Portal>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t("newsletterLinkForm.title")}</DialogTitle>
            <DialogCloseButton />
          </DialogHeader>
          <DialogBody>
            <NewsletterLinkForm initialData={data} onSave={(newData) => handleSave({ data: newData })} />
          </DialogBody>
        </DialogContent>
      </Portal>
    </DialogRoot>
  );
};
