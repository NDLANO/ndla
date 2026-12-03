/**
 * Copyright (c) 2022-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { skipToken, useSuspenseQuery } from "@apollo/client/react";
import { ArrowRightLine } from "@ndla/icons";
import { Button, DialogRoot, DialogTrigger, Heading, Text } from "@ndla/primitives";
import { SafeLink } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import { keyBy } from "@ndla/util";
import { Suspense, useContext, useId } from "react";
import { useTranslation } from "react-i18next";
import { AuthContext } from "../../components/AuthenticationContext";
import { EmptyState } from "../../components/MyNdla/EmptyState";
import { HeartClickIllustration } from "../../components/MyNdla/HeartIllustrations";
import { ListResource } from "../../components/MyNdla/ListResource";
import { LoginModalContent } from "../../components/MyNdla/LoginModalContent";
import { MyNdlaTitle } from "../../components/MyNdla/MyNdlaTitle";
import { SkeletonListIllustration } from "../../components/MyNdla/SkeletonListIllustration";
import { PageTitle } from "../../components/PageTitle";
import { SocialMediaMetadata } from "../../components/SocialMediaMetadata";
import config from "../../config";
import { myndlaLanguages } from "../../i18n";
import {
  recentlyUsedQuery,
  myNdlaResourceMetaSearchQuery,
  favouriteSubjectsQueryDef,
} from "../../mutations/folder/folderQueries";
import { routes } from "../../routeHelpers";
import { GridList } from "../AllSubjectsPage/SubjectCategory";
import { SubjectLink } from "../AllSubjectsPage/SubjectLink";
import { MyNdlaPageSection, MyNdlaPageContent } from "./components/MyNdlaPageSection";
import { MyNdlaPageWrapper } from "./components/MyNdlaPageWrapper";

const StyledList = styled("ul", {
  base: {
    listStyle: "none",
    display: "flex",
    flexDirection: "column",
    gap: "xxsmall",
    width: "full",
  },
});

const StyledArrowRightLine = styled(ArrowRightLine, {
  base: {
    marginInlineStart: "xxsmall",
  },
});

const LoginButton = styled(Button, {
  base: {
    alignSelf: "flex-start",
  },
});

export const MyNdlaPage = () => {
  const { authenticated } = useContext(AuthContext);
  const { t } = useTranslation();

  // const aiLang = i18n.language === "nn" ? "" : ""; // TODO: Readd nn when Jan says so

  return (
    <MyNdlaPageWrapper>
      <PageTitle title={t("htmlTitles.myNdlaPage")} useLocationForCustomPath={true} />
      <SocialMediaMetadata
        title={t("myNdla.myNDLA")}
        description={t("myNdla.description")}
        trackableContent={{ supportedLanguages: myndlaLanguages }}
        imageUrl={`${config.ndlaFrontendDomain}/static/ndla-ai.jpg`}
        useLocationForCanonicalPath={true}
      />
      <MyNdlaPageContent>
        <MyNdlaTitle title={t("myNdla.myNDLA")} />
        <Text textStyle="body.xlarge">
          {authenticated ? t("myNdla.myPage.welcome") : t("myNdla.myPage.loginPitch")}
        </Text>
        {!authenticated && (
          <DialogRoot>
            <DialogTrigger asChild>
              <LoginButton variant="primary">{t("myNdla.myPage.loginPitchButton")}</LoginButton>
            </DialogTrigger>
            <LoginModalContent masthead />
          </DialogRoot>
        )}
      </MyNdlaPageContent>
      <Suspense fallback={null}>
        <FavouriteSubjectsSection />
      </Suspense>
      <Suspense fallback={null}>
        <RecentlyFavouritedSection />
      </Suspense>
    </MyNdlaPageWrapper>
  );
};

const FavouriteSubjectsSection = () => {
  const { user, authenticated, authContextLoaded } = useContext(AuthContext);
  const { t } = useTranslation();
  const favoriteSubjectsHeadingId = useId();

  const recentFavouriteSubjectsQuery = useSuspenseQuery(
    favouriteSubjectsQueryDef,
    !user?.favoriteSubjects.length ? skipToken : { variables: { ids: user.favoriteSubjects.toReversed().slice(0, 4) } },
  );

  if (authenticated && !authContextLoaded) return null;

  const subjects = recentFavouriteSubjectsQuery.data?.subjects ?? [];

  return (
    <MyNdlaPageSection>
      <Heading asChild consumeCss textStyle="heading.small" id={favoriteSubjectsHeadingId}>
        <h2>{t("myNdla.favoriteSubjects.title")}</h2>
      </Heading>
      {subjects.length ? (
        <>
          <GridList aria-labelledby={favoriteSubjectsHeadingId}>
            {subjects.map((subject) => (
              <SubjectLink key={subject.id} favorites={user?.favoriteSubjects} subject={subject} />
            ))}
          </GridList>
          <SafeLink to={routes.myNdla.subjects}>
            {t("myNdla.myPage.favouriteSubjects.viewAll")}
            <StyledArrowRightLine />
          </SafeLink>
        </>
      ) : (
        <>
          <EmptyState
            illustration={<HeartClickIllustration />}
            title={
              authenticated
                ? t("myNdla.emptyState.favoriteSubjects.title")
                : t("myNdla.emptyState.favoriteSubjects.loggedOutTitle")
            }
            description={t("myNdla.emptyState.favoriteSubjects.description")}
          />
          <SafeLink to="/subjects">
            {t("myNdla.emptyState.favoriteSubjects.link")}
            <StyledArrowRightLine />
          </SafeLink>
        </>
      )}
    </MyNdlaPageSection>
  );
};

const RecentlyFavouritedSection = () => {
  const { authenticated } = useContext(AuthContext);
  const { t } = useTranslation();
  const recentlyFavoritedHeadingId = useId();

  const recentlyUsed = useSuspenseQuery(recentlyUsedQuery, authenticated ? {} : skipToken);
  const metaQuery = useSuspenseQuery(
    myNdlaResourceMetaSearchQuery,
    !recentlyUsed.data?.allMyNdlaResources.length
      ? skipToken
      : {
          variables: {
            resources: recentlyUsed.data.allMyNdlaResources.map((r) => ({
              id: r.resourceId,
              path: r.path,
              resourceType: r.resourceType,
            })),
          },
        },
  );

  const keyedData = keyBy(metaQuery.data?.myNdlaResourceMetaSearch ?? [], (r) => `${r.type}${r.id}`);

  const resources = recentlyUsed.data?.allMyNdlaResources ?? [];

  return (
    <MyNdlaPageSection>
      <Heading asChild consumeCss textStyle="heading.small" id={recentlyFavoritedHeadingId}>
        <h2>{t("myNdla.myPage.recentFavourites.title")}</h2>
      </Heading>
      {resources.length ? (
        <>
          <StyledList aria-labelledby={recentlyFavoritedHeadingId}>
            {resources.map((res) => {
              const meta = keyedData[`${res.resourceType}${res.resourceId}`];
              return (
                <li key={res.id}>
                  <ListResource
                    id={res.id}
                    isLoading={false}
                    key={res.id}
                    link={res.path}
                    title={meta ? meta.title : t("myNdla.sharedFolder.resourceRemovedTitle")}
                    resourceImage={{
                      src: meta?.metaImage?.url,
                      alt: "",
                    }}
                    traits={meta?.__typename === "MyNdlaArticleResourceMeta" ? meta.traits : undefined}
                    resourceTypes={meta?.resourceTypes}
                    storedResourceType={res.resourceType}
                  />
                </li>
              );
            })}
          </StyledList>
          <SafeLink to="folders">
            {t("myNdla.myPage.recentFavourites.link")}
            <StyledArrowRightLine />
          </SafeLink>
        </>
      ) : (
        <>
          <EmptyState
            illustration={<SkeletonListIllustration variant="article" />}
            title={t("myNdla.emptyState.resources.title")}
            description={t("myNdla.emptyState.resources.description")}
          />
          <SafeLink to="/search">
            {t("myNdla.emptyState.resources.link")}
            <StyledArrowRightLine />
          </SafeLink>
        </>
      )}
    </MyNdlaPageSection>
  );
};

export default MyNdlaPage;
