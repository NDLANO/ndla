/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Button, DialogCloseTrigger } from "@ndla/primitives";
import type { ContactSectionEmbedData } from "@ndla/types-embed";
import { Formik } from "formik";
import { useCallback, useMemo } from "react";
import { useTranslation } from "react-i18next";
import type { Descendant } from "slate";
import { inlineContentToEditorValue, inlineContentToHTML } from "../../../../util/articleContentConverter";
import { isFormikFormDirty } from "../../../../util/formHelper";
import { FormActionsContainer, FormikForm } from "../../../FormikForm";
import validateFormik, { type RulesType } from "../../../formikValidationSchema";
import { InlineTextField, RadioField } from "../sectionBlocks/SectionBlockFormFields";
import { CONTACT_SECTION_ELEMENT_TYPE } from "./types";

interface Props {
  initialData?: ContactSectionEmbedData;
  onSave: (data: ContactSectionEmbedData) => void;
}

interface ContactSectionFormValues {
  title: Descendant[];
  description: Descendant[];
  background: NonNullable<ContactSectionEmbedData["background"]>;
}

const rules: RulesType<ContactSectionFormValues> = {
  title: { required: true },
};

export const ContactSectionForm = ({ initialData, onSave }: Props) => {
  const { t } = useTranslation();
  const initialValues = useMemo<ContactSectionFormValues>(
    () => ({
      title: inlineContentToEditorValue(initialData?.title ?? "", true),
      description: inlineContentToEditorValue(initialData?.description ?? "", true),
      background: initialData?.background ?? "neutral",
    }),
    [initialData],
  );
  const initialErrors = useMemo(() => validateFormik(initialValues, rules, t), [initialValues, t]);
  const onValidate = useCallback((values: ContactSectionFormValues) => validateFormik(values, rules, t), [t]);

  const onSubmit = useCallback(
    (values: ContactSectionFormValues) => {
      const description = inlineContentToHTML(values.description);
      onSave({
        resource: CONTACT_SECTION_ELEMENT_TYPE,
        title: inlineContentToHTML(values.title),
        description: description || undefined,
        background: values.background,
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
          <InlineTextField name="description" label={t("form.name.description")} submitted={isSubmitting} />
          <RadioField
            name="background"
            label={t("sectionBlocks.background")}
            options={[
              { value: "neutral", label: t("sectionBlocks.backgrounds.neutral") },
              { value: "brand1", label: t("sectionBlocks.backgrounds.brand1") },
            ]}
          />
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
