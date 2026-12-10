/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Button, DialogCloseTrigger } from "@ndla/primitives";
import type { GoalCardEmbedData } from "@ndla/types-embed";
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
  TextField,
} from "../sectionBlocks/SectionBlockFormFields";
import { GOAL_CARD_ELEMENT_TYPE } from "./types";

interface Props {
  initialData?: GoalCardEmbedData;
  onSave: (data: GoalCardEmbedData) => void;
}

interface GoalCardFormValues extends ImageFormValues {
  label?: string;
  title: Descendant[];
  link?: string;
  linkText: Descendant[];
}

const rules: RulesType<GoalCardFormValues> = {
  title: { required: true },
  link: { required: true, url: true, onlyValidateIf: (values) => !!values.link || hasInlineText(values.linkText) },
  linkText: { required: true, onlyValidateIf: (values) => !!values.link },
  metaImageAlt: { required: true, onlyValidateIf: (values) => !!values.metaImageId && !values.isDecorative },
};

const toInitialValues = (data?: GoalCardEmbedData): GoalCardFormValues => ({
  label: data?.label ?? "",
  title: inlineContentToEditorValue(data?.title ?? "", true),
  link: data?.url,
  linkText: inlineContentToEditorValue(data?.urlText ?? "", true),
  metaImageId: data?.imageId,
  metaImageAlt: data?.alt ?? "",
  isDecorative: data?.imageId ? data.alt === undefined : false,
});

export const GoalCardForm = ({ initialData, onSave }: Props) => {
  const { t } = useTranslation();
  const initialValues = useMemo(() => toInitialValues(initialData), [initialData]);
  const initialErrors = useMemo(() => validateFormik(initialValues, rules, t), [initialValues, t]);
  const onValidate = useCallback((values: GoalCardFormValues) => validateFormik(values, rules, t), [t]);

  const onSubmit = useCallback(
    (values: GoalCardFormValues) => {
      onSave({
        resource: GOAL_CARD_ELEMENT_TYPE,
        label: values.label || undefined,
        title: inlineContentToHTML(values.title),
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
          <TextField name="label" label={t("goalCardForm.label")} />
          <InlineTextField name="title" label={t("form.name.title")} submitted={isSubmitting} />
          <LinkFormFields submitted={isSubmitting} />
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
