/**
 * Copyright (c) 2019-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

export { Concept } from "./Concept/Concept";

export { ImageEmbed, getCrop, getFocalPoint } from "./Embed/ImageEmbed";
export { InlineTriggerButton } from "./Embed/InlineTriggerButton";
export { AudioEmbed } from "./Embed/AudioEmbed";
export { H5pEmbed } from "./Embed/H5pEmbed";
export { ExternalEmbed } from "./Embed/ExternalEmbed";
export { IframeEmbed } from "./Embed/IframeEmbed";
export { FootnoteEmbed } from "./Embed/FootnoteEmbed";
export { BrightcoveEmbed } from "./Embed/BrightcoveEmbed";
export { ContentLinkEmbed } from "./Embed/ContentLinkEmbed";
export { RelatedContentEmbed } from "./Embed/RelatedContentEmbed";
export { ConceptEmbed, InlineConcept, BlockConcept } from "./Embed/ConceptEmbed";
export { UnknownEmbed } from "./Embed/UnknownEmbed";
export { UuDisclaimerEmbed } from "./Embed/UuDisclaimerEmbed";
export { CopyrightEmbed } from "./Embed/CopyrightEmbed";
export { CodeEmbed } from "./Embed/CodeEmbed";
export { ConceptInlineTriggerButton } from "./Embed/ConceptInlineTriggerButton";
export { EmbedWrapper } from "./Embed/EmbedWrapper";
export type { EmbedWrapperVariantProps, EmbedWrapperProps } from "./Embed/EmbedWrapper";
export type { HeartButtonType, CanonicalUrlFuncs, RenderContext } from "./Embed/types";

export { LicenseLink } from "./LicenseByline/LicenseLink";
export { EmbedByline } from "./LicenseByline/EmbedByline";

export {
  ArticleWrapper,
  ArticleFooter,
  ArticleHeader,
  ArticleContent,
  ArticleHGroup,
  ArticleTitle,
} from "./Article/Article";
export { BadgesContainer } from "./Article/BadgesContainer";

export { ArticleByline, ArticleBylineAccordionItem } from "./Article/ArticleByline";
export { ArticleFootNotes } from "./Article/ArticleFootNotes";

export { getPossiblyRelativeUrl } from "./utils/relativeUrl";

export { RelatedArticleList, RelatedArticle } from "./RelatedArticleList/RelatedArticleList";

export { FileListEmbed, FileListItem, FileListWrapper } from "./FileList/FileList";
export { File, FileListElement } from "./FileList/File";
export { PdfFile } from "./FileList/PdfFile";

export { FactBox } from "./FactBox/FactBox";

export { ResourceBox } from "./ResourceBox/ResourceBox";

export { AudioPlayer } from "./AudioPlayer/AudioPlayer";
export type { AudioPlayerVariant } from "./AudioPlayer/AudioPlayer";
export { CompactAudioPlayer } from "./AudioPlayer/CompactAudioPlayer";

export { constants } from "./model";
export { contentTypes, contentTypeMapping, resourceEmbedTypeMapping } from "./model/ContentType";
export { subjectTypes, type SubjectType } from "./model/SubjectTypes";
export { subjectCategories, type SubjectCategory } from "./model/SubjectCategories";

export { translationsNB, translationsNN, translationsSE, translationsEN } from "@ndla/locales";

export { Breadcrumb } from "./Breadcrumb/Breadcrumb";
export { HomeBreadcrumb } from "./Breadcrumb/HomeBreadcrumb";
export type { SimpleBreadcrumbItem, IndexedBreadcrumbItem } from "./Breadcrumb/BreadcrumbItem";

export {
  useTagsInputTranslations,
  useTagSelectorTranslations,
  useComboboxTranslations,
  usePaginationTranslations,
  useAudioSearchTranslations,
  useImageSearchTranslations,
  useVideoSearchTranslations,
  useDatePickerTranslations,
} from "./i18n/useComponentTranslations";

export { AnchorHeading } from "./AnchorHeading/AnchorHeading";

export type { TagSelectorControlProps, TagSelectorInputProps, TagSelectorRootProps } from "./TagSelector/TagSelector";

export {
  TagSelectorRoot,
  TagSelectorLabel,
  TagSelectorItemInput,
  TagSelectorTrigger,
  TagSelectorControl,
  TagSelectorClearTrigger,
  TagSelectorInputBase,
  TagSelectorInput,
} from "./TagSelector/TagSelector";

export {
  GenericSelectTrigger,
  GenericSelectIndicator,
  GenericSelectItem,
  GenericSelectItemIndicator,
} from "./Select/Select";

export { Pitch } from "./Pitch/Pitch";
export { KeyFigure, KeyFigureRoot, KeyFigureSubtitle, KeyFigureImage, KeyFigureTitle } from "./KeyFigure/KeyFigure";
export { KeyFigureEmbed } from "./KeyFigure/KeyFigureEmbed";
export { ContactBlock, contactBlockBackgrounds } from "./ContactBlock/ContactBlock";
export type { ContactBlockBackground } from "./ContactBlock/ContactBlock";
export {
  CampaignBlock,
  CampaignBlockContainer,
  CampaignBlockContent,
  CampaignBlockText,
  CampaignBlockSafeLinkButton,
  CampaignBlockImage,
} from "./CampaignBlock/CampaignBlock";
export { CampaignBlockEmbed } from "./CampaignBlock/CampaignBlockEmbed";
export { Grid, GridItem } from "./Grid/Grid";
export type { GridProps as GridType, GridItemProps } from "./Grid/Grid";
export { PageTeaser } from "./PageTeaser/PageTeaser";
export type { PageTeaserProps } from "./PageTeaser/PageTeaser";
export { PageTeaserEmbed } from "./PageTeaser/PageTeaserEmbed";
export { GoalsSection } from "./GoalsSection/GoalsSection";
export type { GoalsSectionProps } from "./GoalsSection/GoalsSection";
export { GoalCard } from "./GoalsSection/GoalCard";
export type { GoalCardProps } from "./GoalsSection/GoalCard";
export { GoalsSectionEmbed, GoalCardEmbed } from "./GoalsSection/GoalsSectionEmbed";
export { QuoteSection } from "./QuoteSection/QuoteSection";
export type { QuoteSectionProps } from "./QuoteSection/QuoteSection";
export { QuoteSectionEmbed } from "./QuoteSection/QuoteSectionEmbed";
export { CallToActionSection } from "./CallToActionSection/CallToActionSection";
export type { CallToActionSectionProps } from "./CallToActionSection/CallToActionSection";
export { CallToActionSectionEmbed } from "./CallToActionSection/CallToActionSectionEmbed";
export { ContactSection } from "./ContactSection/ContactSection";
export type { ContactSectionProps } from "./ContactSection/ContactSection";
export { ContactCard } from "./ContactSection/ContactCard";
export type { ContactCardProps } from "./ContactSection/ContactCard";
export { ContactSectionEmbed, ContactCardEmbed } from "./ContactSection/ContactSectionEmbed";
export { NewsletterLinks } from "./NewsletterLinks/NewsletterLinks";
export type { NewsletterLinksProps } from "./NewsletterLinks/NewsletterLinks";
export { NewsletterLink } from "./NewsletterLinks/NewsletterLink";
export type { NewsletterLinkProps } from "./NewsletterLinks/NewsletterLink";
export { NewsletterLinksEmbed, NewsletterLinkEmbed } from "./NewsletterLinks/NewsletterLinksEmbed";

export { Gloss } from "./Gloss/Gloss";
export { GlossExample } from "./Gloss/GlossExample";

export { LinkBlock } from "./LinkBlock/LinkBlock";
export { LinkBlockSection } from "./LinkBlock/LinkBlockSection";

export type { Article as ArticleType, HeadingLevel } from "./types";

export { CodeBlock } from "./CodeBlock/CodeBlock";
export { codeLanguageOptions } from "./CodeBlock/codeLanguageOptions";

export { ZendeskButton } from "./ZendeskButton/ZendeskButton";

export type { ZendeskButtonProps } from "./ZendeskButton/ZendeskButton";

export { licenseAttributes } from "./utils/licenseAttributes";
