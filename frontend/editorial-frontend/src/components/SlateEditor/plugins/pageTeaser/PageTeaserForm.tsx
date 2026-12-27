/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Button, DialogCloseTrigger } from "@ndla/primitives";
import type { PageTeaserEmbedData } from "@ndla/types-embed";
import { Formik } from "formik";
import { useCallback, useMemo } from "react";
import { useTranslation } from "react-i18next";
import type { Descendant } from "slate";
import { inlineContentToEditorValue, inlineContentToHTML } from "../../../../util/articleContentConverter";
import { isFormikFormDirty } from "../../../../util/formHelper";
import { FormActionsContainer, FormikForm } from "../../../FormikForm";
import validateFormik, { type RulesType } from "../../../formikValidationSchema";
import {
  hasInlineText,
  ImageFormFields,
  type ImageFormValues,
  InlineTextField,
  LinkFormFields,
  RadioField,
} from "../sectionBlocks/SectionBlockFormFields";
import { PAGE_TEASER_ELEMENT_TYPE } from "./types";

interface Props {
  initialData?: PageTeaserEmbedData;
  onSave: (data: PageTeaserEmbedData) => void;
}

interface PageTeaserFormValues extends ImageFormValues {
  title: Descendant[];
  imageSide: NonNullable<PageTeaserEmbedData["imageSide"]>;
  background: NonNullable<PageTeaserEmbedData["background"]>;
  link?: string;
  linkText: Descendant[];
}

const rules: RulesType<PageTeaserFormValues> = {
  title: { required: true },
  link: { required: true, url: true, onlyValidateIf: (values) => !!values.link || hasInlineText(values.linkText) },
  linkText: { required: true, onlyValidateIf: (values) => !!values.link },
  metaImageAlt: { required: true, onlyValidateIf: (values) => !!values.metaImageId && !values.isDecorative },
};

const toInitialValues = (data?: PageTeaserEmbedData): PageTeaserFormValues => ({
  title: inlineContentToEditorValue(data?.title ?? "", true),
  imageSide: data?.imageSide ?? "right",
  background: data?.background ?? "neutral",
  link: data?.url,
  linkText: inlineContentToEditorValue(data?.urlText ?? "", true),
  metaImageId: data?.imageId,
  metaImageAlt: data?.alt ?? "",
  isDecorative: data?.imageId ? data.alt === undefined : false,
});

export const PageTeaserForm = ({ initialData, onSave }: Props) => {
  const { t } = useTranslation();
  const initialValues = useMemo(() => toInitialValues(initialData), [initialData]);
  const initialErrors = useMemo(() => validateFormik(initialValues, rules, t), [initialValues, t]);
  const onValidate = useCallback((values: PageTeaserFormValues) => validateFormik(values, rules, t), [t]);

  const onSubmit = useCallback(
    (values: PageTeaserFormValues) => {
      onSave({
        resource: PAGE_TEASER_ELEMENT_TYPE,
        title: inlineContentToHTML(values.title),
        imageSide: values.imageSide,
        background: values.background,
        url: values.link || undefined,
        urlText: values.link ? inlineContentToHTML(values.linkText) : undefined,
        imageId: values.metaImageId,
        alt: values.metaImageId && !values.isDecorative ? values.metaImageAlt : undefined,
      });
    },
    [onSave],
  );

  return (
    <Formik
      initialValues={initialValues}
      initialErrors={initialErrors}
      onSubmit={onSubmit}
      validateOnMount
      validate={onValidate}
    >
      {({ dirty, isValid, isSubmitting, values }) => (
        <FormikForm>
          <InlineTextField name="title" label={t("form.name.title")} submitted={isSubmitting} />
          <LinkFormFields submitted={isSubmitting} />
          <RadioField
            name="imageSide"
            label={t("form.name.sides")}
            options={[
              { value: "left", label: t("campaignBlockForm.sides.left") },
              { value: "right", label: t("campaignBlockForm.sides.right") },
            ]}
          />
          <RadioField
            name="background"
            label={t("sectionBlocks.background")}
            options={[
              { value: "neutral", label: t("sectionBlocks.backgrounds.neutral") },
              { value: "brand1", label: t("sectionBlocks.backgrounds.brand1") },
            ]}
          />
          <ImageFormFields />
          <FormActionsContainer>
            <DialogCloseTrigger asChild>
              <Button variant="secondary">{t("cancel")}</Button>
            </DialogCloseTrigger>
            <Button disabled={!isFormikFormDirty({ values, initialValues, dirty }) || !isValid} type="submit">
              {t("save")}
            </Button>
          </FormActionsContainer>
        </FormikForm>
      )}
    </Formik>
  );
};
