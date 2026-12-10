/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Button, DialogCloseTrigger } from "@ndla/primitives";
import type { CallToActionSectionEmbedData } from "@ndla/types-embed";
import { Formik } from "formik";
import { useCallback, useMemo } from "react";
import { useTranslation } from "react-i18next";
import type { Descendant } from "slate";
import { inlineContentToEditorValue, inlineContentToHTML } from "../../../../util/articleContentConverter";
import { isFormikFormDirty } from "../../../../util/formHelper";
import { FormActionsContainer, FormikForm } from "../../../FormikForm";
import validateFormik, { type RulesType } from "../../../formikValidationSchema";
import { InlineTextField, LinkFormFields, RadioField } from "../sectionBlocks/SectionBlockFormFields";
import { CALL_TO_ACTION_SECTION_ELEMENT_TYPE } from "./types";

const NO_ICON = "none";
const icons = [NO_ICON, "download", "mail", "rss"] as const;

interface Props {
  initialData?: CallToActionSectionEmbedData;
  onSave: (data: CallToActionSectionEmbedData) => void;
}

interface CallToActionSectionFormValues {
  title: Descendant[];
  description: Descendant[];
  icon: (typeof icons)[number];
  link?: string;
  linkText: Descendant[];
}

const rules: RulesType<CallToActionSectionFormValues> = {
  title: { required: true },
  link: { required: true, url: true },
  linkText: { required: true },
};

export const CallToActionSectionForm = ({ initialData, onSave }: Props) => {
  const { t } = useTranslation();
  const initialValues = useMemo<CallToActionSectionFormValues>(
    () => ({
      title: inlineContentToEditorValue(initialData?.title ?? "", true),
      description: inlineContentToEditorValue(initialData?.description ?? "", true),
      icon: initialData?.icon ?? NO_ICON,
      link: initialData?.url,
      linkText: inlineContentToEditorValue(initialData?.urlText ?? "", true),
    }),
    [initialData],
  );
  const initialErrors = useMemo(() => validateFormik(initialValues, rules, t), [initialValues, t]);
  const onValidate = useCallback((values: CallToActionSectionFormValues) => validateFormik(values, rules, t), [t]);

  const onSubmit = useCallback(
    (values: CallToActionSectionFormValues) => {
      const description = inlineContentToHTML(values.description);
      onSave({
        resource: CALL_TO_ACTION_SECTION_ELEMENT_TYPE,
        title: inlineContentToHTML(values.title),
        description: description || undefined,
        icon: values.icon === NO_ICON ? undefined : values.icon,
        url: values.link ?? "",
        urlText: inlineContentToHTML(values.linkText),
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
          <LinkFormFields submitted={isSubmitting} />
          <RadioField
            name="icon"
            label={t("callToActionSectionForm.icon")}
            options={icons.map((icon) => ({ value: icon, label: t(`callToActionSectionForm.icons.${icon}`) }))}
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
