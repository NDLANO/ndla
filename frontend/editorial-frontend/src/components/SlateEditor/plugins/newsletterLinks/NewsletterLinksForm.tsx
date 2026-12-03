/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Button, DialogCloseTrigger } from "@ndla/primitives";
import type { NewsletterLinksEmbedData } from "@ndla/types-embed";
import { Formik } from "formik";
import { useCallback, useMemo } from "react";
import { useTranslation } from "react-i18next";
import type { Descendant } from "slate";
import { inlineContentToEditorValue, inlineContentToHTML } from "../../../../util/articleContentConverter";
import { isFormikFormDirty } from "../../../../util/formHelper";
import { FormActionsContainer, FormikForm } from "../../../FormikForm";
import validateFormik, { type RulesType } from "../../../formikValidationSchema";
import { InlineTextField } from "../sectionBlocks/SectionBlockFormFields";
import { NEWSLETTER_LINKS_ELEMENT_TYPE } from "./types";

interface Props {
  initialData?: NewsletterLinksEmbedData;
  onSave: (data: NewsletterLinksEmbedData) => void;
}

interface NewsletterLinksFormValues {
  title: Descendant[];
}

const rules: RulesType<NewsletterLinksFormValues> = {
  title: { required: true },
};

export const NewsletterLinksForm = ({ initialData, onSave }: Props) => {
  const { t } = useTranslation();
  const initialValues = useMemo<NewsletterLinksFormValues>(
    () => ({ title: inlineContentToEditorValue(initialData?.title ?? "", true) }),
    [initialData],
  );
  const initialErrors = useMemo(() => validateFormik(initialValues, rules, t), [initialValues, t]);
  const onValidate = useCallback((values: NewsletterLinksFormValues) => validateFormik(values, rules, t), [t]);

  const onSubmit = useCallback(
    (values: NewsletterLinksFormValues) => {
      onSave({ resource: NEWSLETTER_LINKS_ELEMENT_TYPE, title: inlineContentToHTML(values.title) });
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
