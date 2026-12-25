/**
 * Copyright (c) 2023-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { gql } from "@apollo/client";
import { extractEmbedMeta } from "@ndla/article-converter";
import { AccordionRoot, Image, PageContent } from "@ndla/primitives";
import { unreachable } from "@ndla/shared/unreachable";
import { styled } from "@ndla/styled-system/jsx";
import type { ImageMetaData } from "@ndla/types-embed";
import {
  ArticleContent,
  ArticleFooter,
  ArticleWrapper,
  ArticleBylineAccordionItem,
  ImageEmbed,
  getCrop,
  getFocalPoint,
  licenseAttributes,
  type SimpleBreadcrumbItem,
} from "@ndla/ui";
import type { TFunction } from "i18next";
import { type ReactNode, useEffect, useMemo } from "react";
import { useTranslation } from "react-i18next";
import { LdJson } from "../../components/LdJson";
import { LicenseBox } from "../../components/license/LicenseBox";
import { PageTitle } from "../../components/PageTitle";
import { SocialMediaMetadata } from "../../components/SocialMediaMetadata";
import config from "../../config";
import { ABOUT_PATH } from "../../constants";
import type { GQLAboutPageLeaf_ArticleFragment } from "../../graphqlTypes";
import type { Breadcrumb } from "../../interfaces";
import { toAbout } from "../../routeHelpers";
import { getArticleScripts } from "../../util/getArticleScripts";
import { structuredArticleDataFragment } from "../../util/getStructuredDataFromArticle";
import { baseArticleFragment, transformArticle } from "../../util/transformArticle";
import { AboutPageHeader, type AboutPageHeaderLink } from "./AboutPageHeader";

interface Props {
  article: GQLAboutPageLeaf_ArticleFragment;
  crumbs: Breadcrumb[];
}

const StyledArticleContent = styled(ArticleContent, {
  base: {
    overflowX: "visible",
    // Without a visual element above it, the content starts right under the header, which already sets the gap.
    "&:first-child > section:first-child > :first-child": {
      marginBlockStart: "0",
    },
  },
});

const ArticleBody = styled(PageContent, {
  base: {
    overflowX: "clip",
    paddingBlockStart: "xxlarge",
    desktop: {
      paddingBlockStart: "3xlarge",
    },
  },
});

// Normal block flow rather than a grid, so floated images and collapsing margins keep working in ordinary content.
// Full-width sections break out of the text column with container query units.
const LandingArticleContent = styled(ArticleContent, {
  base: {
    "--gutter": "spacing.small",
    "--wide-width": "min(token(sizes.surface.pageMax), calc(100cqi - var(--gutter) * 2))",
    containerType: "inline-size",
    tablet: {
      "--gutter": "spacing.medium",
    },
    "& > section": {
      width: "[min(token(sizes.surface.contentMax), calc(100% - var(--gutter) * 2))]",
      marginInline: "auto",
    },
    "& > section > [data-section]": {
      clear: "both",
      marginInline: "[calc(50% - 50cqi)]",
      textStyle: "body.medium",
    },
    "& > section > [data-section]:first-child": {
      marginBlockStart: "0",
    },
    "& > section > [data-section]:last-child": {
      marginBlockEnd: "0",
    },
    '& > section > [data-embed-type="brightcove"]': {
      clear: "both",
      width: "var(--wide-width)",
      marginInline: "[calc((100% - var(--wide-width)) / 2)]",
    },
  },
});

const getDocumentTitle = (t: TFunction, title: string) => t("htmlTitles.aboutPage", { name: title });

const isImageMeta = (meta: ReturnType<typeof extractEmbedMeta>): meta is ImageMetaData => meta?.resource === "image";

const HeroImage = ({ embed }: { embed: ImageMetaData }) => {
  if (embed.status !== "success") return null;
  return (
    <Image
      src={embed.data.image.imageUrl}
      alt={embed.embedData.alt ?? ""}
      variants={embed.data.image.variants}
      crop={getCrop(embed.embedData)}
      focalPoint={getFocalPoint(embed.embedData)}
      sizes="100vw"
      fetchPriority="high"
    />
  );
};

interface TemplateProps {
  title: ReactNode;
  introduction: ReactNode;
  content: ReactNode;
  licenseProps: ReturnType<typeof licenseAttributes>;
  licenseAccordion: ReactNode;
  breadcrumbs: SimpleBreadcrumbItem[];
  visualElement?: ImageMetaData;
  headerLinks: AboutPageHeaderLink[];
}

const LandingTemplate = ({
  title,
  introduction,
  content,
  licenseProps,
  breadcrumbs,
  visualElement,
  headerLinks,
}: TemplateProps) => (
  <>
    <AboutPageHeader
      title={title}
      introduction={introduction}
      breadcrumbs={breadcrumbs}
      hero={!!visualElement && <HeroImage embed={visualElement} />}
      links={headerLinks}
    />
    <ArticleWrapper {...licenseProps}>
      <LandingArticleContent>{content}</LandingArticleContent>
    </ArticleWrapper>
  </>
);

const ArticleTemplate = ({
  title,
  introduction,
  content,
  licenseProps,
  licenseAccordion,
  breadcrumbs,
  visualElement,
}: TemplateProps) => (
  <>
    <AboutPageHeader variant="article" title={title} introduction={introduction} breadcrumbs={breadcrumbs} />
    <ArticleBody variant="article" gutters="tabletUp">
      <PageContent variant="content" asChild>
        <ArticleWrapper {...licenseProps}>
          {!!visualElement && (
            <ImageEmbed
              embed={{ ...visualElement, embedData: { ...visualElement.embedData, hideByline: "true", caption: "" } }}
            />
          )}
          <StyledArticleContent>{content}</StyledArticleContent>
          <ArticleFooter>{licenseAccordion}</ArticleFooter>
        </ArticleWrapper>
      </PageContent>
    </ArticleBody>
  </>
);

interface AboutPageBodyProps extends TemplateProps {
  pageTemplate: GQLAboutPageLeaf_ArticleFragment["pageTemplate"];
}

const AboutPageBody = ({ pageTemplate, breadcrumbs, ...props }: AboutPageBodyProps) => {
  switch (pageTemplate) {
    case "landing": {
      const isSubpage = breadcrumbs.length > 2;
      return (
        <LandingTemplate
          {...props}
          breadcrumbs={isSubpage ? breadcrumbs : []}
          headerLinks={isSubpage ? [] : props.headerLinks}
        />
      );
    }
    case null:
      return <ArticleTemplate {...props} breadcrumbs={breadcrumbs} />;
    default:
      return unreachable(pageTemplate);
  }
};

export const AboutPageLeaf = ({ article: _article, crumbs }: Props) => {
  const { t, i18n } = useTranslation();
  const oembedUrl = `${config.ndlaFrontendDomain}/oembed?url=${config.ndlaFrontendDomain}/article/${_article.id}`;

  const [article, scripts] = useMemo(() => {
    const transformedArticle = transformArticle(_article, i18n.language, {
      path: `${config.ndlaFrontendDomain}${ABOUT_PATH}/${_article.slug}`,
      articleLanguage: _article.language,
    });
    return [
      {
        ...transformedArticle,
        copyright: {
          ..._article.copyright,
          processed: _article.copyright.processed ?? false,
        },
        introduction: transformedArticle.introduction ?? "",
      },
      getArticleScripts(_article.requiredLibraries, _article.transformedContent.content, i18n.language),
    ];
  }, [_article, i18n.language])!;

  const visualElementContent = _article.visualElementEmbed?.content;
  const visualElement = useMemo(() => {
    if (!visualElementContent) return undefined;
    const embedMeta = extractEmbedMeta(visualElementContent);
    return isImageMeta(embedMeta) ? embedMeta : undefined;
  }, [visualElementContent]);

  useEffect(() => {
    if (window.MathJax && typeof window.MathJax.typeset === "function") {
      try {
        window.MathJax.typeset();
      } catch {
        // do nothing
      }
    }
  });

  const licenseAccordion = (
    <AccordionRoot multiple>
      <ArticleBylineAccordionItem accordionTitle={t("article.useContent")} value="rulesForUse">
        <LicenseBox article={article} copyText={article?.transformedContent?.metaData?.copyText} oembed={null} />
      </ArticleBylineAccordionItem>
    </AccordionRoot>
  );

  return (
    <main>
      <PageTitle title={getDocumentTitle(t, article.title)} useLocationForCustomPath={true} />
      <meta name="pageid" content={`${article.id}`} />
      {scripts?.map((script) => (
        <script key={script.src} src={script.src} type={script.type} async={script.async} defer={script.defer} />
      ))}
      <link rel="alternate" type="application/json+oembed" href={oembedUrl} title={article.title} />
      <LdJson article={_article} breadcrumbItems={crumbs} />
      <SocialMediaMetadata
        title={article.title}
        description={article.metaDescription}
        imageUrl={article.metaImage?.image.imageUrl}
        trackableContent={article}
        useLocationForCanonicalPath={true}
      />
      <AboutPageBody
        pageTemplate={_article.pageTemplate}
        title={article.transformedContent.title}
        introduction={article.transformedContent.introduction}
        content={article.transformedContent.content}
        licenseProps={licenseAttributes(article.copyright?.license?.license, i18n.language, undefined)}
        licenseAccordion={licenseAccordion}
        breadcrumbs={crumbs.map((crumb) => ({ ...crumb, to: crumb.url }))}
        visualElement={visualElement}
        headerLinks={_article.headerLinks.flatMap((link) =>
          link.slug ? [{ id: link.id, title: link.title, to: toAbout(link.slug) }] : [],
        )}
      />
    </main>
  );
};

AboutPageLeaf.fragments = {
  article: gql`
    fragment AboutPageLeaf_Article on Article {
      id
      introduction
      grepCodes
      htmlIntroduction
      created
      updated
      slug
      language
      published
      pageTemplate
      headerLinks {
        id
        title
        slug
      }
      visualElementEmbed {
        content
      }
      requiredLibraries {
        url
        mediaType
      }
      transformedContent(transformArgs: $transformArgs) {
        content
        metaData {
          copyText
        }
      }
      ...BaseArticle
      ...LicenseBox_Article
      ...StructuredArticleData
    }
    ${LicenseBox.fragments.article}
    ${baseArticleFragment}
    ${structuredArticleDataFragment}
  `,
};
