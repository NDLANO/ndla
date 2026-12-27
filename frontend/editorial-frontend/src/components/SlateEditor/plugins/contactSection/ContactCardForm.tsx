/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Button, DialogCloseTrigger } from "@ndla/primitives";
import type { ContactCardEmbedData } from "@ndla/types-embed";
import { Formik } from "formik";
import { useCallback, useMemo } from "react";
import { useTranslation } from "react-i18next";
import { isFormikFormDirty } from "../../../../util/formHelper";
import { FormActionsContainer, FormikForm } from "../../../FormikForm";
import validateFormik, { type RulesType } from "../../../formikValidationSchema";
import { ImageFormFields, type ImageFormValues, TextField } from "../sectionBlocks/SectionBlockFormFields";
import { CONTACT_CARD_ELEMENT_TYPE } from "./types";

interface Props {
  initialData?: ContactCardEmbedData;
  onSave: (data: ContactCardEmbedData) => void;
}

interface ContactCardFormValues extends ImageFormValues {
  name: string;
  jobTitle: string;
  email: string;
  description: string;
  link: string;
}

const rules: RulesType<ContactCardFormValues> = {
  name: { required: true },
  email: { email: true, onlyValidateIf: (values) => !!values.email },
  link: { url: true, onlyValidateIf: (values) => !!values.link },
  metaImageAlt: { required: true, onlyValidateIf: (values) => !!values.metaImageId && !values.isDecorative },
};

const toInitialValues = (data?: ContactCardEmbedData): ContactCardFormValues => ({
  name: data?.name ?? "",
  jobTitle: data?.jobTitle ?? "",
  email: data?.email ?? "",
  description: data?.description ?? "",
  link: data?.url ?? "",
  metaImageId: data?.imageId,
  metaImageAlt: data?.alt ?? "",
  isDecorative: data?.imageId ? data.alt === undefined : false,
});

export const ContactCardForm = ({ initialData, onSave }: Props) => {
  const { t } = useTranslation();
  const initialValues = useMemo(() => toInitialValues(initialData), [initialData]);
  const initialErrors = useMemo(() => validateFormik(initialValues, rules, t), [initialValues, t]);
  const onValidate = useCallback((values: ContactCardFormValues) => validateFormik(values, rules, t), [t]);

  const onSubmit = useCallback(
    (values: ContactCardFormValues) => {
      onSave({
        resource: CONTACT_CARD_ELEMENT_TYPE,
        name: values.name,
        jobTitle: values.jobTitle || undefined,
        email: values.email || undefined,
        description: values.description || undefined,
        url: values.link || undefined,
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
      {({ dirty, isValid, values }) => (
        <FormikForm>
          <TextField name="name" label={t("form.name.name")} />
          <TextField name="jobTitle" label={t("form.name.jobTitle")} />
          <TextField name="email" label={t("form.name.email")} type="email" />
          <TextField name="description" label={t("form.name.description")} />
          <TextField name="link" label={t("form.name.link")} />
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
