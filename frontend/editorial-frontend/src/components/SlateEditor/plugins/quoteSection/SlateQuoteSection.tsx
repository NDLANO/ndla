/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Portal } from "@ark-ui/react/portal";
import { DialogBody, DialogContent, DialogHeader, DialogRoot, DialogTitle } from "@ndla/primitives";
import { EmbedWrapper, QuoteSection } from "@ndla/ui";
import parse from "html-react-parser";
import { useTranslation } from "react-i18next";
import type { Editor } from "slate";
import type { RenderElementProps } from "slate-react";
import { DialogCloseButton } from "../../../DialogCloseButton";
import { useEditableElement } from "../../utils/useEditableElement";
import { SectionBlockButtons } from "../sectionBlocks/SectionBlockButtons";
import { QuoteSectionForm } from "./QuoteSectionForm";
import type { QuoteSectionElement } from "./types";

interface Props extends RenderElementProps {
  element: QuoteSectionElement;
  editor: Editor;
}

export const SlateQuoteSection = ({ element, editor, attributes, children }: Props) => {
  const { t } = useTranslation();
  const { handleRemove, handleSave, dialogProps } = useEditableElement(element, editor);
  const data = element.data;

  return (
    <DialogRoot size="large" {...dialogProps}>
      <EmbedWrapper {...attributes} data-testid="slate-quote-section" contentEditable={false}>
        <SectionBlockButtons
          editLabel={t("quoteSectionForm.title")}
          deleteLabel={t("quoteSectionForm.delete")}
          testId="quote-section"
          onRemove={handleRemove}
        />
        <QuoteSection
          quote={data ? <span lang={data.language}>{parse(data.quote)}</span> : t("quoteSectionForm.title")}
          caption={data?.caption}
        />
        {children}
      </EmbedWrapper>
      <Portal>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t("quoteSectionForm.title")}</DialogTitle>
            <DialogCloseButton />
          </DialogHeader>
          <DialogBody>
            <QuoteSectionForm initialData={data} onSave={(newData) => handleSave({ data: newData })} />
          </DialogBody>
        </DialogContent>
      </Portal>
    </DialogRoot>
  );
};
