/**
 * Copyright (c) 2023-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { LIST_ELEMENT_TYPE } from "@ndla/editor";
import { ContentEditableFieldLabel } from "@ndla/editor-components";
import { LinkMedium } from "@ndla/icons";
import { Button, FieldErrorMessage, FieldRoot, IconButton } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { useField, useFormikContext } from "formik";
import { useCallback, useState } from "react";
import { useTranslation } from "react-i18next";
import type { Descendant, Element } from "slate";
import { AlertDialog } from "../../../../components/AlertDialog/AlertDialog";
import { EditMarkupLink } from "../../../../components/EditMarkupLink";
import { FieldWarning } from "../../../../components/Form/FieldWarning";
import { SegmentHeader } from "../../../../components/Form/SegmentHeader";
import { FormField } from "../../../../components/FormField";
import { FormActionsContainer, FormContent } from "../../../../components/FormikForm";
import LastUpdatedLine from "../../../../components/LastUpdatedLine/LastUpdatedLine";
import { AUDIO_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/audio/audioTypes";
import { frontpageActions, landingPageActions } from "../../../../components/SlateEditor/plugins/blockPicker/actions";
import { createBlockpickerOptions } from "../../../../components/SlateEditor/plugins/blockPicker/options";
import SlateBlockPicker from "../../../../components/SlateEditor/plugins/blockPicker/SlateBlockPicker";
import { BLOCK_QUOTE_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/blockquote/blockquoteTypes";
import { CODE_BLOCK_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/codeBlock/types";
import { COMMENT_BLOCK_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/comment/block/types";
import { EXTERNAL_ELEMENT_TYPE, IFRAME_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/external/types";
import { FILE_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/file/types";
import {
  GOAL_CARD_ELEMENT_TYPE,
  GOALS_SECTION_ELEMENT_TYPE,
} from "../../../../components/SlateEditor/plugins/goalsSection/types";
import { GRID_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/grid/types";
import { H5P_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/h5p/types";
import { IMAGE_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/image/types";
import { KEY_FIGURE_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/keyFigure/types";
import { PAGE_TEASER_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/pageTeaser/types";
import { PITCH_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/pitch/types";
import { TABLE_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/table/types";
import { UNSUPPORTED_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/unsupported/types";
import { UnsupportedElement } from "../../../../components/SlateEditor/plugins/unsupported/UnsupportedElement";
import { BRIGHTCOVE_ELEMENT_TYPE } from "../../../../components/SlateEditor/plugins/video/types";
import RichTextEditor from "../../../../components/SlateEditor/RichTextEditor";
import { DRAFT_HTML_SCOPE, SAVE_DEBOUNCE_MS } from "../../../../constants";
import { isFormikFormDirty } from "../../../../util/formHelper";
import { useBasePathname } from "../../../../util/localePath";
import { toCreateFrontPageArticle, toEditMarkup } from "../../../../util/routeHelpers";
import { findNodesByType } from "../../../../util/slateHelpers";
import { useDebouncedCallback } from "../../../../util/useDebouncedCallback";
import { IngressField, TitleField, SlugField } from "../../../FormikForm";
import type { FrontpageArticleFormType } from "../../../FormikForm/articleFormHooks";
import VisualElementField from "../../../FormikForm/components/VisualElementField";
import { useSession } from "../../../Session/SessionProvider";
import { frontpagePlugins } from "./frontpagePlugins";
import { frontpageRenderers } from "./frontpageRenderers";
import { PageTemplateField } from "./PageTemplateField";

const StyledDiv = styled("div", {
  base: {
    display: "flex",
    width: "full",
    justifyContent: "space-between",
  },
});

const visualElements = [
  H5P_ELEMENT_TYPE,
  BRIGHTCOVE_ELEMENT_TYPE,
  AUDIO_ELEMENT_TYPE,
  EXTERNAL_ELEMENT_TYPE,
  IFRAME_ELEMENT_TYPE,
  IMAGE_ELEMENT_TYPE,
];

const actions = [
  TABLE_ELEMENT_TYPE,
  CODE_BLOCK_ELEMENT_TYPE,
  FILE_ELEMENT_TYPE,
  GRID_ELEMENT_TYPE,
  COMMENT_BLOCK_ELEMENT_TYPE,
].concat(visualElements);

const actionsToShowInAreas = {
  details: actions,
  aside: actions,
  framedContent: actions,
  "table-cell": [IMAGE_ELEMENT_TYPE],
  "grid-cell": [IMAGE_ELEMENT_TYPE, KEY_FIGURE_ELEMENT_TYPE, PITCH_ELEMENT_TYPE],
};

const illegalAreas: Element["type"][] = [
  BLOCK_QUOTE_ELEMENT_TYPE,
  LIST_ELEMENT_TYPE,
  PAGE_TEASER_ELEMENT_TYPE,
  GOALS_SECTION_ELEMENT_TYPE,
  GOAL_CARD_ELEMENT_TYPE,
];

interface Props {
  articleLanguage: string;
}

const editorPlugins = frontpagePlugins.concat(frontpageRenderers);

const FrontpageArticleFormContent = ({ articleLanguage }: Props) => {
  const { userPermissions } = useSession();
  const { t } = useTranslation();
  const [field, meta, helpers] = useField("content");

  const { initialValues, values, isSubmitting } = useFormikContext<FrontpageArticleFormType>();
  const { slug, id, creators, language, pageTemplate } = values;

  const [showAlert, setShowAlert] = useState(false);
  const pathname = useBasePathname();
  const isCreatePage = toCreateFrontPageArticle() === pathname;

  const onInitialNormalized = useCallback(
    (value: Descendant[]) => {
      if (
        isFormikFormDirty({ values: { ...values, content: value }, initialValues, dirty: true }) ||
        findNodesByType(value, UNSUPPORTED_ELEMENT_TYPE).length
      ) {
        setShowAlert(true);
      }
    },
    [initialValues, values],
  );

  const debouncedOnChange = useDebouncedCallback(helpers.setValue, SAVE_DEBOUNCE_MS);

  const [editSlug, setEditSlug] = useState(false);

  return (
    <FormContent>
      <div>
        {editSlug && slug !== undefined ? <SlugField /> : <TitleField />}
        <StyledDiv>
          <FormField name="revised">
            {({ field, helpers }) => (
              <LastUpdatedLine
                creators={creators}
                published={field.value}
                allowEdit={true}
                onChange={helpers.setValue}
              />
            )}
          </FormField>
          {!!slug && (
            <IconButton
              aria-label={t("form.slug.edit")}
              title={t("form.slug.edit")}
              variant={editSlug ? "secondary" : "clear"}
              onClick={() => setEditSlug(!editSlug)}
            >
              <LinkMedium />
            </IconButton>
          )}
        </StyledDiv>
      </div>
      <IngressField />
      <PageTemplateField />
      <VisualElementField types={["image"]} />
      <AlertDialog
        title={t("editorFooter.changeHeader")}
        label={t("editorFooter.changeHeader")}
        show={!!showAlert && !isCreatePage}
        text={t("form.content.normalizedOnLoad")}
        onCancel={() => setShowAlert(false)}
        severity="warning"
      >
        <FormActionsContainer>
          <Button variant="secondary" onClick={() => setShowAlert(false)}>
            {t("alertDialog.continue")}
          </Button>
        </FormActionsContainer>
      </AlertDialog>
      <FieldRoot invalid={!!meta.error}>
        <SegmentHeader>
          <ContentEditableFieldLabel>{t("form.content.label")}</ContentEditableFieldLabel>
          {!!id && !!userPermissions?.includes(DRAFT_HTML_SCOPE) && (
            <EditMarkupLink to={toEditMarkup(id, language ?? "")} title={t("editMarkup.linkTitle")} />
          )}
        </SegmentHeader>
        <RichTextEditor
          language={articleLanguage}
          blockPicker={
            <SlateBlockPicker
              actions={pageTemplate === "landing" ? landingPageActions : frontpageActions}
              articleLanguage={articleLanguage}
              {...createBlockpickerOptions({ actionsToShowInAreas, illegalAreas })}
            />
          }
          placeholder={t("form.content.placeholder")}
          value={field.value}
          submitted={isSubmitting}
          plugins={editorPlugins}
          data-testid="frontpage-article-content"
          onChange={debouncedOnChange}
          onInitialNormalized={onInitialNormalized}
          renderInvalidElement={(props) => <UnsupportedElement {...props} />}
        />

        <FieldErrorMessage>{meta.error}</FieldErrorMessage>
        <FieldWarning name={field.name} />
      </FieldRoot>
    </FormContent>
  );
};

export default FrontpageArticleFormContent;
