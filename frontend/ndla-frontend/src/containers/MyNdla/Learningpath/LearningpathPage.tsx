/**
 * Copyright (c) 2024-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Heading, Text } from "@ndla/primitives";
import { SafeLinkButton } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import { Suspense } from "react";
import { useTranslation } from "react-i18next";
import { MyNdlaTitle } from "../../../components/MyNdla/MyNdlaTitle";
import { PageRainbowSpinner } from "../../../components/PageSpinner";
import { PageTitle } from "../../../components/PageTitle";
import { routes } from "../../../routeHelpers";
import { PrivateRoute } from "../../PrivateRoute/PrivateRoute";
import { MyNdlaPageSection, MyNdlaPageContent } from "../components/MyNdlaPageSection";
import { MyNdlaPageWrapper } from "../components/MyNdlaPageWrapper";
import { LearningpathList } from "./components/LearningpathList";
import { SAVED_LEARNINGPATHS_HEADING_ID, SavedLearningpathList } from "./components/SavedLearningpathList";

const Component = () => {
  return <PrivateRoute element={<LearningpathPage />} />;
};

const StyledSafeLinkButton = styled(SafeLinkButton, {
  base: {
    alignSelf: "flex-start",
  },
});

export const LearningpathPage = () => {
  const { t } = useTranslation();

  return (
    <MyNdlaPageWrapper>
      <PageTitle title={t("htmlTitles.learningpathsPage")} useLocationForCustomPath={true} />
      <MyNdlaPageContent>
        <MyNdlaTitle title={t("myNdla.learningpath.title")} />
        <Text>{t("myNdla.learningpath.description")}</Text>
      </MyNdlaPageContent>
      <MyNdlaPageSection>
        <StyledSafeLinkButton to={routes.myNdla.learningpathNew} variant="secondary" size="small">
          {t("myNdla.learningpath.createLearningpath")}
        </StyledSafeLinkButton>
        <LearningpathList />
      </MyNdlaPageSection>
      <MyNdlaPageSection>
        <Heading textStyle="heading.small" asChild consumeCss id={SAVED_LEARNINGPATHS_HEADING_ID}>
          <h2>{t("myNdla.learningpath.savedLearningpaths.title")}</h2>
        </Heading>
        <Suspense fallback={<PageRainbowSpinner />}>
          <SavedLearningpathList />
        </Suspense>
      </MyNdlaPageSection>
    </MyNdlaPageWrapper>
  );
};

export default Component;
