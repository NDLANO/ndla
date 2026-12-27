/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Portal } from "@ark-ui/react/portal";
import { DialogBody, DialogContent, DialogHeader, DialogRoot, DialogTitle } from "@ndla/primitives";
import { PageTeaser } from "@ndla/ui";
import parse from "html-react-parser";
import { useTranslation } from "react-i18next";
import type { Editor } from "slate";
import type { RenderElementProps } from "slate-react";
import { DialogCloseButton } from "../../../DialogCloseButton";
import { useEditableElement } from "../../utils/useEditableElement";
import { preventLinkNavigation, SectionBlockButtons, sectionBlockClass } from "../sectionBlocks/SectionBlockButtons";
import { SectionBlockImage } from "../sectionBlocks/SectionBlockImage";
import { PageTeaserForm } from "./PageTeaserForm";
import type { PageTeaserElement } from "./types";

interface Props extends RenderElementProps {
  element: PageTeaserElement;
  editor: Editor;
}

export const SlatePageTeaser = ({ element, editor, attributes, children }: Props) => {
  const { t } = useTranslation();
  const { handleRemove, handleSave, dialogProps } = useEditableElement(element, editor);
  const data = element.data;

  return (
    <DialogRoot size="large" {...dialogProps}>
      <PageTeaser
        {...attributes}
        inEditor
        className={sectionBlockClass}
        onClickCapture={preventLinkNavigation}
        data-testid="slate-page-teaser"
        title={data ? parse(data.title) : t("pageTeaserForm.title")}
        imageSide={data?.imageSide}
        background={data?.background}
        image={data?.imageId ? <SectionBlockImage imageId={data.imageId} alt={data.alt} /> : undefined}
        link={data?.url ? { url: data.url, text: parse(data.urlText ?? "") } : undefined}
      >
        <SectionBlockButtons
          editLabel={t("pageTeaserForm.title")}
          deleteLabel={t("pageTeaserForm.delete")}
          testId="page-teaser"
          onRemove={handleRemove}
        />
        {children}
      </PageTeaser>
      <Portal>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t("pageTeaserForm.title")}</DialogTitle>
            <DialogCloseButton />
          </DialogHeader>
          <DialogBody>
            <PageTeaserForm initialData={data} onSave={(newData) => handleSave({ data: newData })} />
          </DialogBody>
        </DialogContent>
      </Portal>
    </DialogRoot>
  );
};
