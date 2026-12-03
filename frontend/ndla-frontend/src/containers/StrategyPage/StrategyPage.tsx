/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { DownloadLine } from "@ndla/icons";
import { Button } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import { CallToActionSection, GoalCard, GoalsSection, PageTeaser, QuoteSection } from "@ndla/ui";
import { useTranslation } from "react-i18next";
import { PageTitle } from "../../components/PageTitle";
import { SocialMediaMetadata } from "../../components/SocialMediaMetadata";
import config from "../../config";
import { toAbout } from "../../routeHelpers";
import { AboutPageHeader } from "../AboutPageV2/AboutPageHeader";
import { getStrategyContent, STRATEGY_SLUG, strategyPdfUrl } from "./strategyContent";

const DownloadLink = styled(Button, {
  base: {
    color: "text.default",
  },
});

export const StrategyPage = () => {
  const { t, i18n } = useTranslation();
  const content = getStrategyContent(i18n.language);

  return (
    <main>
      <PageTitle title={t("htmlTitles.aboutPage", { name: content.title })} useLocationForCustomPath={true} />
      <SocialMediaMetadata
        type="website"
        title={content.title}
        description={content.metaDescription}
        imageUrl={`${config.ndlaFrontendDomain}/static/strategi/og-image.jpg`}
        trackableContent={{ supportedLanguages: ["nb", "nn", "en"] }}
        useLocationForCanonicalPath={true}
      />
      <AboutPageHeader
        title={content.title}
        introduction={content.introduction}
        hero={
          <img
            src="/static/strategi/hero.webp"
            srcSet="/static/strategi/hero-1440.webp 1440w, /static/strategi/hero.webp 2880w"
            sizes="100vw"
            alt=""
            width={2880}
            height={1094}
            fetchPriority="high"
            style={{ objectPosition: "bottom" }}
          />
        }
        breadcrumbs={[
          { name: t("breadcrumb.toFrontpage"), to: "/" },
          { name: content.aboutNdla, to: toAbout("om-ndla") },
          { name: content.title, to: toAbout(STRATEGY_SLUG) },
        ]}
      />
      <PageTeaser
        title={content.teaser.title}
        image={<img src="/static/strategi/teaser.webp" alt="" width={1080} height={720} loading="lazy" />}
      >
        <p>{content.teaser.description}</p>
      </PageTeaser>
      <GoalsSection title={content.goals.title} description={content.goals.description}>
        {content.goals.items.map((goal) => (
          <GoalCard
            key={goal.label}
            label={goal.label}
            title={goal.title}
            image={
              <img src={goal.image.src} alt="" width={goal.image.width} height={goal.image.height} loading="lazy" />
            }
          >
            <ul>
              {goal.points.map((point) => (
                <li key={point}>{point}</li>
              ))}
            </ul>
          </GoalCard>
        ))}
      </GoalsSection>
      <QuoteSection quote={content.quote.text} caption={content.quote.caption} />
      <CallToActionSection
        title={content.callToAction.title}
        description={content.callToAction.description}
        icon={<DownloadLine />}
      >
        <DownloadLink variant="link" asChild consumeCss>
          <a href={strategyPdfUrl} download>
            {content.callToAction.linkText}
            <DownloadLine />
          </a>
        </DownloadLink>
      </CallToActionSection>
    </main>
  );
};

export default StrategyPage;
