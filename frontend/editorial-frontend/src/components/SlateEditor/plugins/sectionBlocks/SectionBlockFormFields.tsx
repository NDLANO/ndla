/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { CheckboxIndicator } from "@ark-ui/react/checkbox";
import { ContentEditableFieldLabel } from "@ndla/editor-components";
import { CheckLine } from "@ndla/icons";
import {
  CheckboxControl,
  CheckboxHiddenInput,
  CheckboxLabel,
  CheckboxRoot,
  FieldErrorMessage,
  FieldInput,
  FieldLabel,
  FieldRoot,
  RadioGroupItem,
  RadioGroupItemControl,
  RadioGroupItemHiddenInput,
  RadioGroupItemText,
  RadioGroupLabel,
  RadioGroupRoot,
} from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { useFormikContext } from "formik";
import { useTranslation } from "react-i18next";
import { type Descendant, Node } from "slate";
import InlineImageSearch from "../../../../containers/ConceptPage/components/InlineImageSearch";
import { InlineField } from "../../../../containers/FormikForm/InlineField";
import { FormField } from "../../../FormField";
import { RichTextIndicator } from "../../RichTextIndicator";

const StyledCheckboxRoot = styled(CheckboxRoot, {
  base: {
    width: "fit",
  },
});

const TwoColumns = styled("div", {
  base: {
    display: "grid",
    gridTemplateColumns: "1fr 1fr",
    gap: "xsmall",
  },
});

export interface ImageFormValues {
  metaImageId?: string;
  metaImageAlt?: string;
  isDecorative?: boolean;
}

export const ImageFormFields = () => {
  const { t } = useTranslation();
  const { values } = useFormikContext<ImageFormValues>();
  return (
    <>
      <InlineImageSearch name="metaImageId" disableAltEditing hideAltText />
      {!values.isDecorative && !!values.metaImageId && (
        <FormField name="metaImageAlt">
          {({ field, meta }) => (
            <FieldRoot invalid={!!meta.error}>
              <FieldLabel>{t("form.name.metaImageAlt")}</FieldLabel>
              <FieldInput {...field} />
              <FieldErrorMessage>{meta.error}</FieldErrorMessage>
            </FieldRoot>
          )}
        </FormField>
      )}
      {!!values.metaImageId && (
        <FormField name="isDecorative">
          {({ field, meta, helpers }) => (
            <FieldRoot invalid={!!meta.error}>
              <StyledCheckboxRoot
                checked={field.value}
                onCheckedChange={(details) => helpers.setValue(details.checked)}
              >
                <CheckboxControl>
                  <CheckboxIndicator asChild>
                    <CheckLine />
                  </CheckboxIndicator>
                </CheckboxControl>
                <CheckboxLabel>{t("form.image.isDecorative")}</CheckboxLabel>
                <CheckboxHiddenInput />
              </StyledCheckboxRoot>
            </FieldRoot>
          )}
        </FormField>
      )}
    </>
  );
};

interface InlineTextFieldProps {
  name: string;
  label: string;
  submitted: boolean;
}

export const InlineTextField = ({ name, label, submitted }: InlineTextFieldProps) => (
  <FormField<Descendant[]> name={name}>
    {({ field, helpers, meta }) => (
      <FieldRoot invalid={!!meta.error}>
        <ContentEditableFieldLabel>
          {label}
          <RichTextIndicator />
        </ContentEditableFieldLabel>
        <InlineField {...field} placeholder={label} submitted={submitted} onChange={helpers.setValue} />
        <FieldErrorMessage>{meta.error}</FieldErrorMessage>
      </FieldRoot>
    )}
  </FormField>
);

interface TextFieldProps {
  name: string;
  label: string;
  type?: string;
}

export const TextField = ({ name, label, type }: TextFieldProps) => (
  <FormField name={name}>
    {({ field, meta }) => (
      <FieldRoot invalid={!!meta.error}>
        <FieldLabel>{label}</FieldLabel>
        <FieldInput {...field} value={field.value ?? ""} type={type} />
        <FieldErrorMessage>{meta.error}</FieldErrorMessage>
      </FieldRoot>
    )}
  </FormField>
);

export const hasInlineText = (value: Descendant[]) => value.some((node) => Node.string(node).trim() !== "");

export const LinkFormFields = ({ submitted }: { submitted: boolean }) => {
  const { t } = useTranslation();
  return (
    <TwoColumns>
      <TextField name="link" label={t("form.name.link")} />
      <InlineTextField name="linkText" label={t("form.name.linkText")} submitted={submitted} />
    </TwoColumns>
  );
};

interface RadioFieldProps<T extends string> {
  name: string;
  label: string;
  options: readonly { value: T; label: string }[];
}

export const RadioField = <T extends string>({ name, label, options }: RadioFieldProps<T>) => (
  <FormField name={name}>
    {({ field, helpers }) => (
      <FieldRoot>
        <RadioGroupRoot
          value={field.value}
          orientation="horizontal"
          onValueChange={(details) => helpers.setValue(details.value)}
        >
          <RadioGroupLabel>{label}</RadioGroupLabel>
          {options.map((option) => (
            <RadioGroupItem value={option.value} key={option.value}>
              <RadioGroupItemControl />
              <RadioGroupItemText>{option.label}</RadioGroupItemText>
              <RadioGroupItemHiddenInput />
            </RadioGroupItem>
          ))}
        </RadioGroupRoot>
      </FieldRoot>
    )}
  </FormField>
);
