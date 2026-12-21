/**
 * Copyright (c) 2025-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { gql } from "@apollo/client";
import { Portal } from "@ark-ui/react/portal";
import {
  Badge,
  Button,
  DialogBody,
  DialogContent,
  DialogHeader,
  DialogRoot,
  DialogTitle,
  DialogTrigger,
  ListItemHeading,
  ListItemRoot,
  Text,
} from "@ndla/primitives";
import { SafeLink } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import { linkOverlay, visuallyHidden } from "@ndla/styled-system/patterns";
import { BadgesContainer } from "@ndla/ui";
import parse from "html-react-parser";
import { useTranslation } from "react-i18next";
import { DialogCloseButton } from "../../components/DialogCloseButton";
import { RELEVANCE_SUPPLEMENTARY } from "../../constants";
import type { GQLSearchResult_SearchResultFragment } from "../../graphqlTypes";
import { LtiEmbed } from "../../lti/LtiEmbed";
import { useLtiContext } from "../../LtiContext";
import { useListItemTraits } from "../../util/listItemTraits";

interface Props {
  searchResult: GQLSearchResult_SearchResultFragment;
}

const StyledListItemRoot = styled(ListItemRoot, {
  base: {
    borderStyle: "none",
    flexDirection: "column",
    gap: "small",
    alignItems: "flex-start",
    paddingInline: "xsmall",
    _hover: {
      backgroundColor: "background.default",
    },
  },
});

const StyledButton = styled(Button, {
  base: {
    marginInlineStart: "3xsmall",
    position: "relative",
    zIndex: "docked",
  },
});

const MetaWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "4xsmall",
  },
});

const resultUrl = (result: GQLSearchResult_SearchResultFragment, isLti: boolean, language: string) => {
  if (result.__typename === "NodeSearchResult") {
    // search returns full URL for nodes
    return "/f/".concat(result.url.split("/f/").pop() ?? "");
  }
  if (isLti) {
    const commonPath = `/lti/article-iframe/${language ? `${language}/` : ""}`;
    const publicId = result.contexts[0]?.publicId;
    if (publicId) {
      return `${commonPath}${publicId}/${result.id}`;
    }
    return `${commonPath}article/${result.id}`;
  } else if (result.contexts.length) {
    return result.context?.url ?? result.contexts[0]?.url;
  } else {
    const isLearningpath = result.url.includes("learningpath-api");
    const id = result.url.split("/").pop();
    return isLearningpath ? `/learningpaths/${id}` : `/article/${id}`;
  }
};

export const SearchResult = ({ searchResult }: Props) => {
  const { t, i18n } = useTranslation();
  const ltiContext = useLtiContext();
  const context = searchResult.context ?? searchResult.contexts?.[0];
  const nodeType =
    searchResult.__typename === "NodeSearchResult" ? "subject" : context?.url.startsWith("/e") ? "topic" : undefined;

  const listItemTraits = useListItemTraits({
    relevanceId: context?.relevanceId,
    resourceType: nodeType,
    resourceTypes: context?.resourceTypes,
    traits:
      searchResult.__typename === "ArticleSearchResult" || searchResult.__typename === "LearningpathSearchResult"
        ? searchResult.traits
        : undefined,
  });

  return (
    <StyledListItemRoot asChild consumeCss search>
      <li>
        {!!context?.breadcrumbs[0] && (
          <Text color="text.subtle" textStyle="label.small" fontSize="xxsmall">
            <span className={visuallyHidden()}>{`${t("breadcrumb.subject")}: ${context.breadcrumbs[0]}`}</span>
            <span aria-hidden>{context.breadcrumbs[0]}</span>
            {searchResult.contexts.length > 1 && (
              <DialogRoot>
                <DialogTrigger asChild>
                  <StyledButton variant="link">
                    {t("searchPage.context.dialogTrigger", {
                      count: searchResult.contexts.length - 1,
                    })}
                  </StyledButton>
                </DialogTrigger>
                <Portal>
                  <DialogContent>
                    <DialogHeader>
                      <DialogTitle>{t("searchPage.context.dialogHeading")}</DialogTitle>
                      <DialogCloseButton />
                    </DialogHeader>
                    <DialogBody>
                      <ul>
                        {searchResult.contexts.map((c) => (
                          <li key={c.url}>
                            <SafeLink to={c.url || ""}>{searchResult.title}</SafeLink>
                            <Text
                              textStyle="label.small"
                              aria-label={`${t("breadcrumb.breadcrumb")}: ${c.breadcrumbs.join(", ")}. ${c.relevanceId === RELEVANCE_SUPPLEMENTARY ? t("resource.tooltipAdditionalTopic") : t("resource.tooltipCoreTopic")}`}
                            >
                              {c.breadcrumbs.join(" › ")}
                            </Text>
                          </li>
                        ))}
                      </ul>
                    </DialogBody>
                  </DialogContent>
                </Portal>
              </DialogRoot>
            )}
          </Text>
        )}
        <MetaWrapper>
          <ListItemHeading asChild consumeCss textStyle="label.medium" css={linkOverlay.raw()}>
            <SafeLink to={resultUrl(searchResult, ltiContext, i18n.language) ?? ""}>
              {searchResult.__typename === "ArticleSearchResult" ||
              searchResult.__typename === "LearningpathSearchResult"
                ? parse(searchResult.htmlTitle)
                : searchResult.title}
            </SafeLink>
          </ListItemHeading>
          {!!searchResult.metaDescription && (
            <Text textStyle="label.small" fontWeight="normal" fontSize="xxsmall">
              {searchResult.metaDescription}
            </Text>
          )}
        </MetaWrapper>
        <BadgesContainer>
          {listItemTraits.map((trait) => (
            <Badge size="xsmall" key={`${searchResult.id}-${trait}`}>
              {trait}
            </Badge>
          ))}
        </BadgesContainer>
        {!!ltiContext && (
          <LtiEmbed
            item={{
              id: searchResult.id,
              title: searchResult.title,
              url: searchResult.context?.url ?? searchResult.contexts[0]?.url ?? "",
            }}
          />
        )}
      </li>
    </StyledListItemRoot>
  );
};

SearchResult.fragments = {
  searchResult: gql`
    fragment SearchResult_SearchResult on SearchResult {
      id
      url
      title
      ... on ArticleSearchResult {
        htmlTitle
        traits
      }
      ... on LearningpathSearchResult {
        htmlTitle
        traits
      }
      metaDescription
      context {
        contextId
        publicId
        url
        relevanceId
        breadcrumbs
        resourceTypes {
          id
          name
        }
      }
      contexts {
        contextId
        publicId
        url
        breadcrumbs
        relevanceId
        resourceTypes {
          id
          name
        }
      }
    }
  `,
};
