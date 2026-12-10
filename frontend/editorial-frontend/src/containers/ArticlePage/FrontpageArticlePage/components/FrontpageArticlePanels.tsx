/**
 * Copyright (c) 2023-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { PageContent, SwitchControl, SwitchHiddenInput, SwitchLabel, SwitchRoot, SwitchThumb } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import type { ArticleRevisionHistoryDTO, ArticleDTO, PageTemplate } from "@ndla/types-backend/draft-api";
import { useField, useFormikContext } from "formik";
import { useMemo } from "react";
import { useTranslation } from "react-i18next";
import FormAccordion from "../../../../components/Accordion/FormAccordion";
import FormAccordions from "../../../../components/Accordion/FormAccordions";
import { STORED_HIDE_COMMENTS } from "../../../../constants";
import { CopyrightFieldGroup, VersionAndNotesPanel, MetaDataField } from "../../../FormikForm";
import type { FrontpageArticleFormType } from "../../../FormikForm/articleFormHooks";
import { useLocalStorageBooleanState } from "../../../WelcomePage/hooks/storedFilterHooks";
import CommentSection, { RESET_COMMENTS_STATUSES } from "../../components/CommentSection";
import PanelTitleWithChangeIndicator from "../../components/PanelTitleWithChangeIndicator";
import RevisionNotes from "../../components/RevisionNotes";
import type { FlatArticleKeys } from "../../components/types";
import FrontpageArticleFormContent from "./FrontpageArticleFormContent";

const StyledWrapper = styled("div", {
  base: {
    display: "grid",
  },
  variants: {
    showComments: {
      true: {
        gridTemplateColumns: "minmax(0, 1fr) token(spacing.surface.xxsmall)",
      },
      false: {
        gridTemplateColumns: "minmax(0, 1fr)",
      },
    },
  },
});

const StyledControls = styled("div", {
  base: {
    display: "flex",
    gap: "small",
    justifyContent: "flex-end",
  },
});

interface Props {
  article?: ArticleDTO;
  articleRevisionHistory: ArticleRevisionHistoryDTO | undefined;
  articleLanguage: string;
  articleChanged: boolean;
}

const FrontpageArticlePanels = ({ article, articleRevisionHistory, articleLanguage, articleChanged }: Props) => {
  const [hideComments, setHideComments] = useLocalStorageBooleanState(STORED_HIDE_COMMENTS);
  const { t } = useTranslation();
  const { errors } = useFormikContext<FrontpageArticleFormType>();
  const [pageTemplateField, , pageTemplateHelpers] = useField<PageTemplate | undefined>("pageTemplate");
  const isLandingPage = pageTemplateField.value === "landing";

  const contentTitleFields = useMemo<FlatArticleKeys[]>(
    () => ["title.title", "introduction.introduction", "content.content"],
    [],
  );
  const copyrightFields = useMemo<FlatArticleKeys[]>(() => ["copyright"], []);

  const removeComments = RESET_COMMENTS_STATUSES.some((s) => s === article?.status.current);

  return (
    <>
      <StyledControls>
        <SwitchRoot
          checked={isLandingPage}
          onCheckedChange={(details) => pageTemplateHelpers.setValue(details.checked ? "landing" : undefined)}
        >
          <SwitchLabel>{t("frontpageArticleForm.isFrontpageArticle.toggleArticle")}</SwitchLabel>
          <SwitchControl>
            <SwitchThumb />
          </SwitchControl>
          <SwitchHiddenInput />
        </SwitchRoot>
        {!removeComments && (
          <SwitchRoot checked={!hideComments} onCheckedChange={() => setHideComments(!hideComments)}>
            <SwitchLabel>{t("form.comment.showComments")}</SwitchLabel>
            <SwitchControl>
              <SwitchThumb />
            </SwitchControl>
            <SwitchHiddenInput />
          </SwitchRoot>
        )}
      </StyledControls>
      <StyledWrapper showComments={!hideComments}>
        <FormAccordions defaultOpen={["frontpage-article-content"]}>
          <FormAccordion
            id={"frontpage-article-content"}
            title={
              <PanelTitleWithChangeIndicator
                title={t("form.contentSection")}
                article={article}
                articleRevisionHistory={articleRevisionHistory}
                fieldsToIndicatedChangesFor={contentTitleFields}
              />
            }
            hasError={!!(errors.title || errors.introduction || errors.content)}
          >
            <PageContent variant={isLandingPage ? "page" : "content"}>
              <FrontpageArticleFormContent articleLanguage={articleLanguage} />
            </PageContent>
          </FormAccordion>
          <FormAccordion
            id={"frontpage-article-copyright"}
            title={
              <PanelTitleWithChangeIndicator
                title={t("form.copyrightSection")}
                article={article}
                articleRevisionHistory={articleRevisionHistory}
                fieldsToIndicatedChangesFor={copyrightFields}
              />
            }
            hasError={!!(errors.creators || errors.rightsholders || errors.processors || errors.license)}
          >
            <CopyrightFieldGroup />
          </FormAccordion>
          <FormAccordion
            id={"frontpage-article-metadata"}
            title={t("form.metadataSection")}
            hasError={!!(errors.metaDescription || errors.metaImageAlt || errors.tags)}
          >
            <MetaDataField articleLanguage={articleLanguage} />
          </FormAccordion>
          <FormAccordion
            id={"frontpage-article-revisions"}
            title={t("form.name.revisions")}
            hasError={!!errors.revisionMeta || !!errors.revisionError}
          >
            <RevisionNotes />
          </FormAccordion>
          {!!article && (
            <FormAccordion
              id={"frontpage-article-workflow"}
              title={t("form.workflowSection")}
              hasError={!!errors.notes}
            >
              <VersionAndNotesPanel
                article={article}
                articleRevisionHistory={articleRevisionHistory}
                type="standard"
                currentLanguage={articleLanguage}
                articleChanged={articleChanged}
              />
            </FormAccordion>
          )}
        </FormAccordions>
        {!hideComments && !removeComments && <CommentSection />}
      </StyledWrapper>
    </>
  );
};

export default FrontpageArticlePanels;
