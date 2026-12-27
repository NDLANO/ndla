/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Portal } from "@ark-ui/react/portal";
import { DialogBody, DialogContent, DialogHeader, DialogRoot, DialogTitle, Text } from "@ndla/primitives";
import { CallToActionSectionEmbed, EmbedWrapper } from "@ndla/ui";
import { useTranslation } from "react-i18next";
import type { Editor } from "slate";
import type { RenderElementProps } from "slate-react";
import { DialogCloseButton } from "../../../DialogCloseButton";
import { useEditableElement } from "../../utils/useEditableElement";
import { preventLinkNavigation, SectionBlockButtons } from "../sectionBlocks/SectionBlockButtons";
import { CallToActionSectionForm } from "./CallToActionSectionForm";
import type { CallToActionSectionElement } from "./types";

interface Props extends RenderElementProps {
  element: CallToActionSectionElement;
  editor: Editor;
}

export const SlateCallToActionSection = ({ element, editor, attributes, children }: Props) => {
  const { t } = useTranslation();
  const { handleRemove, handleSave, dialogProps } = useEditableElement(element, editor);
  const data = element.data;

  return (
    <DialogRoot size="large" {...dialogProps}>
      <EmbedWrapper
        {...attributes}
        data-testid="slate-call-to-action-section"
        contentEditable={false}
        onClickCapture={preventLinkNavigation}
      >
        <SectionBlockButtons
          editLabel={t("callToActionSectionForm.title")}
          deleteLabel={t("callToActionSectionForm.delete")}
          testId="call-to-action-section"
          onRemove={handleRemove}
        />
        {data ? (
          <CallToActionSectionEmbed
            embed={{ resource: data.resource, embedData: data, status: "success", data: undefined }}
          />
        ) : (
          <Text>{t("callToActionSectionForm.title")}</Text>
        )}
        {children}
      </EmbedWrapper>
      <Portal>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t("callToActionSectionForm.title")}</DialogTitle>
            <DialogCloseButton />
          </DialogHeader>
          <DialogBody>
            <CallToActionSectionForm initialData={data} onSave={(newData) => handleSave({ data: newData })} />
          </DialogBody>
        </DialogContent>
      </Portal>
    </DialogRoot>
  );
};
