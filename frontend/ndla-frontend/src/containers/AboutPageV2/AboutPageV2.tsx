/**
 * Copyright (c) 2023-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { gql, type TypedDocumentNode } from "@apollo/client";
import { skipToken, useSuspenseQuery } from "@apollo/client/react";
import { Suspense } from "react";
import { useTranslation } from "react-i18next";
import { useParams } from "react-router";
import { ContentPlaceholder } from "../../components/ContentPlaceholder";
import { DefaultErrorMessagePage } from "../../components/DefaultErrorMessage";
import type { GQLAboutPageQuery, GQLAboutPageQueryVariables } from "../../graphqlTypes";
import { NotFoundPage } from "../NotFoundPage/NotFoundPage";
import { AboutPageLeaf } from "./AboutPageLeaf";
import { findBreadcrumb, getBreadcrumb } from "./aboutPageUtils";

const frontpageMenuFragment = gql`
  fragment AboutPage_FrontpageMenu on FrontpageMenu {
    articleId
    article {
      id
      title
      slug
    }
  }
`;

const aboutPageQuery: TypedDocumentNode<GQLAboutPageQuery, GQLAboutPageQueryVariables> = gql`
  query aboutPage($slug: String!, $transformArgs: TransformedArticleContentInput) {
    article(id: $slug) {
      ...AboutPageLeaf_Article
    }
    frontpage {
      ...AboutPage_FrontpageMenu
      menu {
        ...AboutPage_FrontpageMenu
        menu {
          ...AboutPage_FrontpageMenu
          menu {
            ...AboutPage_FrontpageMenu
          }
        }
      }
    }
  }
  ${AboutPageLeaf.fragments.article}
  ${frontpageMenuFragment}
`;

const AboutPageContent = () => {
  const { t } = useTranslation();
  const { slug } = useParams();
  const { error, data } = useSuspenseQuery(aboutPageQuery, !slug ? skipToken : { variables: { slug } });

  if (error) {
    return <DefaultErrorMessagePage error={error} />;
  }

  if (!data?.article || !data.frontpage) {
    return <NotFoundPage />;
  }

  const crumb = findBreadcrumb(data.frontpage.menu, slug);

  return <AboutPageLeaf article={data.article} crumbs={getBreadcrumb(crumb, t)} />;
};

const AboutPage = () => (
  <Suspense fallback={<ContentPlaceholder variant="article" />}>
    <AboutPageContent />
  </Suspense>
);

export default AboutPage;
