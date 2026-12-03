/**
 * Copyright (c) 2023-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { skipToken, useSuspenseQuery } from "@apollo/client/react";
import { ArrowRightLine } from "@ndla/icons";
import { Skeleton } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { Suspense, useContext } from "react";
import { useTranslation } from "react-i18next";
import { AuthContext } from "../../../components/AuthenticationContext";
import { EmptyState } from "../../../components/MyNdla/EmptyState";
import { HeartClickIllustration } from "../../../components/MyNdla/HeartIllustrations";
import { MyNdlaTitle } from "../../../components/MyNdla/MyNdlaTitle";
import { PageTitle } from "../../../components/PageTitle";
import { favouriteSubjectsQueryDef } from "../../../mutations/folder/folderQueries";
import { useLocaleNavigate } from "../../../util/localePath";
import { GridList } from "../../AllSubjectsPage/SubjectCategory";
import { SubjectLink } from "../../AllSubjectsPage/SubjectLink";
import { PrivateRoute } from "../../PrivateRoute/PrivateRoute";
import { MyNdlaPageSection, MyNdlaPageContent } from "../components/MyNdlaPageSection";
import { MyNdlaPageWrapper } from "../components/MyNdlaPageWrapper";
import { PageActions } from "../components/PageActions";
import type { MenuItemProps } from "../components/SettingsMenu";

const LoadingGrid = styled("div", {
  base: {
    display: "grid",
    gridTemplateColumns: "1fr",
    columnGap: "xxlarge",
    gap: "xsmall",
    tablet: {
      gridTemplateColumns: "1fr 1fr",
    },
  },
});

const LoadingItem = styled(Skeleton, {
  base: {
    height: "xxlarge",
    width: "full",
  },
});

const LoadingSubjects = () => (
  <LoadingGrid>
    <LoadingItem />
    <LoadingItem />
    <LoadingItem />
    <LoadingItem />
  </LoadingGrid>
);

const Component = () => {
  return <PrivateRoute element={<FavoriteSubjectsPage />} />;
};

export const FavoriteSubjectsPage = () => {
  const { t } = useTranslation();
  const navigate = useLocaleNavigate();

  const menuItems: MenuItemProps[] = [
    {
      type: "link",
      value: "allSubjects",
      icon: <ArrowRightLine size="small" />,
      text: t("subjectsPage.allSubjects"),
      link: "/subjects",
      onClick: () => navigate("/subjects"),
    },
  ];

  return (
    <MyNdlaPageWrapper>
      <PageTitle title={t("htmlTitles.mySubjectsPage")} useLocationForCustomPath={true} />
      <MyNdlaPageContent>
        <MyNdlaTitle title={t("myNdla.favoriteSubjects.title")} />
      </MyNdlaPageContent>
      <MyNdlaPageSection>
        <PageActions actions={menuItems} />
        <Suspense fallback={<LoadingSubjects />}>
          <FavoriteSubjectsList />
        </Suspense>
      </MyNdlaPageSection>
    </MyNdlaPageWrapper>
  );
};

const FavoriteSubjectsList = () => {
  const { t } = useTranslation();
  const { user, authContextLoaded } = useContext(AuthContext);
  const favouriteSubjectsQuery = useSuspenseQuery(
    favouriteSubjectsQueryDef,
    !user?.favoriteSubjects.length ? skipToken : { variables: { ids: user.favoriteSubjects.toReversed() } },
  );

  if (!authContextLoaded) {
    return <LoadingSubjects />;
  }

  if (!favouriteSubjectsQuery.data?.subjects?.length) {
    return (
      <EmptyState
        illustration={<HeartClickIllustration />}
        title={t("myNdla.emptyState.favoriteSubjects.title")}
        description={t("myNdla.emptyState.favoriteSubjects.description")}
      />
    );
  }

  return (
    <GridList>
      {favouriteSubjectsQuery.data.subjects.map((subject) => (
        <SubjectLink subject={subject} key={subject.id} favorites={user?.favoriteSubjects ?? []} />
      ))}
    </GridList>
  );
};

export default Component;
