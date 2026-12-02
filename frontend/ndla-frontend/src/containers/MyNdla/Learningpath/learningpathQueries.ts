/**
 * Copyright (c) 2024-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { gql, type TypedDocumentNode } from "@apollo/client";
import { learningpathFragment } from "../../../fragments/learningpathFragments";
import type {
  GQLMyLearningpathsQuery,
  GQLMyNdlaLearningpathQuery,
  GQLMyNdlaLearningpathQueryVariables,
  GQLOpengraphQuery,
  GQLOpengraphQueryVariables,
  GQLMyLearningpathsQueryVariables,
} from "../../../graphqlTypes";

export const myLearningpathQuery: TypedDocumentNode<GQLMyLearningpathsQuery, GQLMyLearningpathsQueryVariables> = gql`
  query MyLearningpaths($page: Int, $pageSize: Int, $sort: String, $includeSteps: Boolean = false) {
    myLearningpaths(page: $page, pageSize: $pageSize, sort: $sort) {
      totalCount
      page
      pageSize
      results {
        ...MyNdlaLearningpath
      }
    }
  }
  ${learningpathFragment}
`;

export const learningpathQueryDef: TypedDocumentNode<GQLMyNdlaLearningpathQuery, GQLMyNdlaLearningpathQueryVariables> =
  gql`
    query myNdlaLearningpath($pathId: String!, $includeSteps: Boolean = true) {
      myNdlaLearningpath(pathId: $pathId) {
        ...MyNdlaLearningpath
      }
    }
    ${learningpathFragment}
  `;

export const opengraphQueryDef: TypedDocumentNode<GQLOpengraphQuery, GQLOpengraphQueryVariables> = gql`
  query opengraph($url: String!) {
    opengraph(url: $url) {
      title
      description
      imageUrl
      url
    }
  }
`;
