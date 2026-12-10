/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Button, DialogCloseTrigger } from "@ndla/primitives";
import type { QuoteSectionEmbedData } from "@ndla/types-embed";
import { Formik } from "formik";
import { useCallback, useMemo } from "react";
import { useTranslation } from "react-i18next";
import type { Descendant } from "slate";
import { inlineContentToEditorValue, inlineContentToHTML } from "../../../../util/articleContentConverter";
import { isFormikFormDirty } from "../../../../util/formHelper";
import { FormActionsContainer, FormikForm } from "../../../FormikForm";
import validateFormik, { type RulesType } from "../../../formikValidationSchema";
import { InlineTextField, RadioField, TextField } from "../sectionBlocks/SectionBlockFormFields";
import { QUOTE_SECTION_ELEMENT_TYPE } from "./types";

const SAME_AS_ARTICLE = "article";
const languages = [SAME_AS_ARTICLE, "nb", "nn", "en", "se"] as const;

interface Props {
  initialData?: QuoteSectionEmbedData;
  onSave: (data: QuoteSectionEmbedData) => void;
}

interface QuoteSectionFormValues {
  quote: Descendant[];
  language: (typeof languages)[number];
  caption?: string;
}

const rules: RulesType<QuoteSectionFormValues> = {
  quote: { required: true, translationKey: "quoteSectionForm.quote" },
};

export const QuoteSectionForm = ({ initialData, onSave }: Props) => {
  const { t } = useTranslation();
  const initialValues = useMemo<QuoteSectionFormValues>(
    () => ({
      quote: inlineContentToEditorValue(initialData?.quote ?? "", true),
      language: (languages.find((lang) => lang === initialData?.language) ??
        SAME_AS_ARTICLE) as QuoteSectionFormValues["language"],
      caption: initialData?.caption ?? "",
    }),
    [initialData],
  );
  const initialErrors = useMemo(() => validateFormik(initialValues, rules, t), [initialValues, t]);
  const onValidate = useCallback((values: QuoteSectionFormValues) => validateFormik(values, rules, t), [t]);

  const onSubmit = useCallback(
    (values: QuoteSectionFormValues) => {
      onSave({
        resource: QUOTE_SECTION_ELEMENT_TYPE,
        quote: inlineContentToHTML(values.quote),
        language: values.language === SAME_AS_ARTICLE ? undefined : values.language,
        caption: values.caption || undefined,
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
          <InlineTextField name="quote" label={t("quoteSectionForm.quote")} submitted={isSubmitting} />
          <RadioField
            name="language"
            label={t("quoteSectionForm.language")}
            options={languages.map((lang) => ({
              value: lang,
              label: lang === SAME_AS_ARTICLE ? t("quoteSectionForm.sameAsArticle") : t(`languages.${lang}`),
            }))}
          />
          <TextField name="caption" label={t("quoteSectionForm.caption")} />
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
