/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { DownloadLine } from "@ndla/icons";
import { SafeLinkButton } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import { CallToActionSection, GoalCard, GoalsSection, PageTeaser, QuoteSection } from "@ndla/ui";
import { useTranslation } from "react-i18next";
import { PageTitle } from "../../components/PageTitle";
import { SocialMediaMetadata } from "../../components/SocialMediaMetadata";
import config from "../../config";
import { toAbout } from "../../routeHelpers";
import { getStrategyContent, STRATEGY_SLUG, strategyPdfUrl } from "./strategyContent";
import { StrategyHeader } from "./StrategyHeader";

const DownloadLink = styled(SafeLinkButton, {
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
      <StrategyHeader
        title={content.title}
        introduction={content.introduction}
        imageSrc="/static/strategi/hero.webp"
        breadcrumbs={[
          { name: t("breadcrumb.toFrontpage"), to: "/" },
          { name: content.aboutNdla, to: toAbout("om-ndla") },
          { name: content.title, to: toAbout(STRATEGY_SLUG) },
        ]}
      />
      <PageTeaser
        title={content.teaser.title}
        description={content.teaser.description}
        image={<img src="/static/strategi/teaser.webp" alt="" width={1080} height={720} loading="lazy" />}
      />
      <GoalsSection title={content.goals.title} description={content.goals.description}>
        {content.goals.items.map((goal) => (
          <GoalCard
            key={goal.label}
            label={goal.label}
            title={goal.title}
            points={goal.points}
            image={
              <img src={goal.image.src} alt="" width={goal.image.width} height={goal.image.height} loading="lazy" />
            }
          />
        ))}
      </GoalsSection>
      <QuoteSection
        quote={content.quote.lang ? <span lang={content.quote.lang}>{content.quote.text}</span> : content.quote.text}
        caption={content.quote.caption}
      />
      {!!strategyPdfUrl && (
        <CallToActionSection
          title={content.callToAction.title}
          description={content.callToAction.description}
          icon={<DownloadLine />}
        >
          <DownloadLink to={strategyPdfUrl} variant="link">
            {content.callToAction.linkText}
            <DownloadLine />
          </DownloadLink>
        </CallToActionSection>
      )}
    </main>
  );
};

export default StrategyPage;
