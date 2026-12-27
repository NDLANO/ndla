/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Button, DialogCloseTrigger } from "@ndla/primitives";
import type { NewsletterLinkEmbedData } from "@ndla/types-embed";
import { Formik } from "formik";
import { useCallback, useMemo } from "react";
import { useTranslation } from "react-i18next";
import type { Descendant } from "slate";
import { inlineContentToEditorValue, inlineContentToHTML } from "../../../../util/articleContentConverter";
import { isFormikFormDirty } from "../../../../util/formHelper";
import { FormActionsContainer, FormikForm } from "../../../FormikForm";
import validateFormik, { type RulesType } from "../../../formikValidationSchema";
import { InlineTextField, TextField } from "../sectionBlocks/SectionBlockFormFields";
import { NEWSLETTER_LINK_ELEMENT_TYPE } from "./types";

interface Props {
  initialData?: NewsletterLinkEmbedData;
  onSave: (data: NewsletterLinkEmbedData) => void;
}

interface NewsletterLinkFormValues {
  title: Descendant[];
  link: string;
  date: string;
  description: string;
}

const rules: RulesType<NewsletterLinkFormValues> = {
  title: { required: true },
  link: { required: true, url: true },
};

export const NewsletterLinkForm = ({ initialData, onSave }: Props) => {
  const { t } = useTranslation();
  const initialValues = useMemo<NewsletterLinkFormValues>(
    () => ({
      title: inlineContentToEditorValue(initialData?.title ?? "", true),
      link: initialData?.url ?? "",
      date: initialData?.date ?? "",
      description: initialData?.description ?? "",
    }),
    [initialData],
  );
  const initialErrors = useMemo(() => validateFormik(initialValues, rules, t), [initialValues, t]);
  const onValidate = useCallback((values: NewsletterLinkFormValues) => validateFormik(values, rules, t), [t]);

  const onSubmit = useCallback(
    (values: NewsletterLinkFormValues) => {
      onSave({
        resource: NEWSLETTER_LINK_ELEMENT_TYPE,
        title: inlineContentToHTML(values.title),
        url: values.link,
        date: values.date || undefined,
        description: values.description || undefined,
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
          <TextField name="link" label={t("form.name.link")} />
          <TextField name="date" label={t("newsletterLinkForm.date")} type="date" />
          <TextField name="description" label={t("form.name.description")} />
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
