/**
 * Copyright (c) 2016-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { tDynamic } from "@ndla/locales";
import type { ArticleRevisionHistoryDTO, ArticleDTO } from "@ndla/types-backend/draft-api";
import type { Node } from "@ndla/types-backend/taxonomy-api";
import { memo } from "react";
import { useTranslation } from "react-i18next";
import { getExpirationDate } from "../../util/revisionHelpers";
import { lowerCased } from "../../util/translationKeys";
import { DISCLAIMER_ELEMENT_TYPE } from "../SlateEditor/plugins/uuDisclaimer/types";
import HeaderActions from "./HeaderActions";
import { HeaderCurrentLanguagePill } from "./HeaderCurrentLanguagePill";
import HeaderInformation from "./HeaderInformation";

export type FormHeaderType = "topic-article" | "standard" | "frontpage-article";

interface Props {
  language: string;
  article?: ArticleDTO;
  articleRevisionHistory?: ArticleRevisionHistoryDTO;
  type: FormHeaderType;
  nodes: Node[] | undefined;
}

const HeaderWithLanguage = ({ type, article, articleRevisionHistory, language, nodes }: Props) => {
  const { t } = useTranslation();

  const isNewLanguage = !!article && !article.supportedLanguages.includes(language);
  const statusText = article?.status?.current ? t(`form.status.${lowerCased(article.status.current)}`) : "";
  const published = article?.status?.current === "PUBLISHED" || article?.status?.other?.includes("PUBLISHED");
  const hasDisclaimer =
    !!article?.disclaimer?.disclaimer ||
    !!article?.content?.content.includes(`data-resource="${DISCLAIMER_ELEMENT_TYPE}"`);

  return (
    <header>
      <HeaderInformation
        type={type}
        statusText={statusText}
        isNewLanguage={isNewLanguage}
        title={article?.title?.title}
        id={article?.id}
        published={published}
        expirationDate={getExpirationDate(article?.revisions)}
        responsibleId={article?.responsible?.responsibleId}
        language={language}
        slug={article?.slug}
        traits={article?.traits}
        nodes={nodes}
        hasDisclaimer={hasDisclaimer}
      />
      {article ? (
        <HeaderActions
          id={article.id}
          articleRevisionHistory={articleRevisionHistory}
          language={language}
          supportedLanguages={article.supportedLanguages}
          disableDelete={article.supportedLanguages.length === 1}
          article={article}
          noStatus={false}
          isNewLanguage={isNewLanguage}
          type={type}
        />
      ) : (
        <HeaderCurrentLanguagePill>{tDynamic(t, `languages.${language}`)}</HeaderCurrentLanguagePill>
      )}
    </header>
  );
};

export default memo(HeaderWithLanguage);
