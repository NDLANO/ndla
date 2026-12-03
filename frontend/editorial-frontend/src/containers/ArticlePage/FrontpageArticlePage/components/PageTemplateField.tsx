/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import {
  FieldRoot,
  RadioGroupItem,
  RadioGroupItemControl,
  RadioGroupItemHiddenInput,
  RadioGroupItemText,
  RadioGroupLabel,
  RadioGroupRoot,
} from "@ndla/primitives";
import { type PageTemplate, pageTemplateValues } from "@ndla/types-backend/draft-api";
import { useTranslation } from "react-i18next";
import { FormField } from "../../../../components/FormField";

const NO_TEMPLATE = "none";

export const PageTemplateField = () => {
  const { t } = useTranslation();
  const options = [NO_TEMPLATE, ...pageTemplateValues] as const;

  return (
    <FormField name="pageTemplate">
      {({ field, helpers }) => (
        <FieldRoot>
          <RadioGroupRoot
            value={field.value ?? NO_TEMPLATE}
            orientation="horizontal"
            onValueChange={(details) =>
              helpers.setValue(details.value === NO_TEMPLATE ? undefined : (details.value as PageTemplate))
            }
          >
            <RadioGroupLabel>{t("frontpageArticleForm.pageTemplate.label")}</RadioGroupLabel>
            {options.map((option) => (
              <RadioGroupItem value={option} key={option}>
                <RadioGroupItemControl />
                <RadioGroupItemText>{t(`frontpageArticleForm.pageTemplate.${option}`)}</RadioGroupItemText>
                <RadioGroupItemHiddenInput />
              </RadioGroupItem>
            ))}
          </RadioGroupRoot>
        </FieldRoot>
      )}
    </FormField>
  );
};
