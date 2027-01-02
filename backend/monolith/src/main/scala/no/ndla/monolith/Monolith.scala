/*
 * Part of NDLA monolith
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 *
 */

package no.ndla.monolith

import no.ndla.articleapi.ArticleApiProperties
import no.ndla.audioapi.AudioApiProperties
import no.ndla.common.configuration.BaseProps
import no.ndla.conceptapi.ConceptApiProperties
import no.ndla.draftapi.DraftApiProperties
import no.ndla.frontpageapi.FrontpageApiProperties
import no.ndla.imageapi.ImageApiProperties
import no.ndla.learningpathapi.LearningpathApiProperties
import no.ndla.monolith.MonolithApp.*
import no.ndla.monolith.adapters.*
import no.ndla.myndlaapi.MyNdlaApiProperties
import no.ndla.network.NdlaClient
import no.ndla.network.clients.{
  FrontpageApiClient,
  HttpFrontpageApiClient,
  HttpMyNDLAApiClient,
  HttpSearchApiClient,
  MyNDLAApiClient,
  SearchApiClient,
}
import no.ndla.network.tapir.{NdlaTapirMain, TapirApplication}
import no.ndla.oembedproxy.OEmbedProxyProperties
import no.ndla.searchapi.SearchApiProperties
import no.ndla.{
  articleapi,
  audioapi,
  conceptapi,
  draftapi,
  frontpageapi,
  imageapi,
  learningpathapi,
  myndlaapi,
  oembedproxy,
  searchapi,
}

/** The Scala applications the monolith runs, wired to call each other in-process. A client is swapped for its
  * in-process adapter only when the application it calls runs in the monolith too; otherwise it stays HTTP.
  */
class Monolith(val enabled: Set[MonolithApp]) {
  private def has(app: MonolithApp): Boolean = enabled.contains(app)

  private def article      = articleApi.componentRegistry
  private def concept      = conceptApi.componentRegistry
  private def draft        = draftApi.componentRegistry
  private def frontpage    = frontpageApi.componentRegistry
  private def learningpath = learningpathApi.componentRegistry
  private def myndla       = myndlaApi.componentRegistry
  private def oembed       = oembedProxy.componentRegistry
  private def search       = searchApi.componentRegistry

  private def myndlaClient(using BaseProps, NdlaClient): MyNDLAApiClient =
    if (has(MyndlaApi)) InProcessMyNDLAApiClient(myndla)
    else new HttpMyNDLAApiClient

  private def searchClient(using props: BaseProps, ndlaClient: NdlaClient): SearchApiClient =
    if (has(SearchApi)) InProcessSearchApiClient(search)
    else HttpSearchApiClient(props.SearchApiUrl)

  lazy val articleApi: articleapi.MainClass = articleapi.MainClass(
    new ArticleApiProperties,
    p =>
      new articleapi.ComponentRegistry(p) {
        override implicit lazy val myndlaApiClient: MyNDLAApiClient                              = myndlaClient
        override implicit lazy val searchApiClient: SearchApiClient                              = searchClient
        override implicit lazy val frontpageApiClient: articleapi.integration.FrontpageApiClient =
          if (has(FrontpageApi)) InProcessArticleFrontpageApiClient(frontpage)
          else new articleapi.integration.HttpFrontpageApiClient
      },
  )

  lazy val audioApi: audioapi.MainClass = audioapi.MainClass(
    new AudioApiProperties,
    p =>
      new audioapi.ComponentRegistry(p) {
        override implicit lazy val myndlaApiClient: MyNDLAApiClient = myndlaClient
      },
  )

  lazy val conceptApi: conceptapi.MainClass = conceptapi.MainClass(
    new ConceptApiProperties,
    p =>
      new conceptapi.ComponentRegistry(p) {
        override implicit lazy val myndlaApiClient: MyNDLAApiClient = myndlaClient
        override implicit lazy val searchApiClient: SearchApiClient = searchClient
      },
  )

  lazy val draftApi: draftapi.MainClass = draftapi.MainClass(
    new DraftApiProperties,
    p =>
      new draftapi.ComponentRegistry(p) {
        override implicit lazy val myndlaApiClient: MyNDLAApiClient                        = myndlaClient
        override implicit lazy val searchApiClient: SearchApiClient                        = searchClient
        override implicit lazy val articleApiClient: draftapi.integration.ArticleApiClient =
          if (has(ArticleApi)) InProcessArticleApiClient(article)
          else new draftapi.integration.HttpArticleApiClient
        override implicit lazy val learningpathApiClient: draftapi.integration.LearningpathApiClient =
          if (has(LearningpathApi)) InProcessDraftLearningpathApiClient(learningpath)
          else new draftapi.integration.HttpLearningpathApiClient
      },
  )

  lazy val frontpageApi: frontpageapi.MainClass = frontpageapi.MainClass(
    new FrontpageApiProperties,
    p =>
      new frontpageapi.ComponentRegistry(p) {
        override implicit lazy val myndlaApiClient: MyNDLAApiClient = myndlaClient
      },
  )

  lazy val imageApi: imageapi.MainClass = imageapi.MainClass(
    new ImageApiProperties,
    p =>
      new imageapi.ComponentRegistry(p) {
        override implicit lazy val myndlaApiClient: MyNDLAApiClient = myndlaClient
      },
  )

  lazy val learningpathApi: learningpathapi.MainClass = learningpathapi.MainClass(
    new LearningpathApiProperties,
    p =>
      new learningpathapi.ComponentRegistry(p) {
        override implicit lazy val myndlaApiClient: MyNDLAApiClient                             = myndlaClient
        override implicit lazy val searchApiClient: learningpathapi.integration.SearchApiClient =
          if (has(SearchApi)) InProcessLearningpathSearchApiClient(search)
          else new learningpathapi.integration.HttpSearchApiClient
        override implicit lazy val oembedProxyClient: learningpathapi.integration.OembedProxyClient =
          if (has(OembedProxy)) InProcessOembedProxyClient(oembed)
          else new learningpathapi.integration.HttpOembedProxyClient
      },
  )

  lazy val myndlaApi: myndlaapi.MainClass = myndlaapi.MainClass(
    new MyNdlaApiProperties,
    p =>
      new myndlaapi.ComponentRegistry(p) {
        override implicit lazy val searchApiClient: myndlaapi.integration.SearchApiClient =
          if (has(SearchApi)) InProcessMyndlaSearchApiClient(search)
          else new myndlaapi.integration.HttpSearchApiClient
        override implicit lazy val learningPathApiClient: myndlaapi.integration.LearningPathApiClient =
          if (has(LearningpathApi)) InProcessMyndlaLearningPathApiClient(learningpath)
          else new myndlaapi.integration.HttpLearningPathApiClient
      },
  )

  lazy val oembedProxy: oembedproxy.MainClass = oembedproxy.MainClass(
    new OEmbedProxyProperties,
    p =>
      new oembedproxy.ComponentRegistry(p) {
        override implicit lazy val myndlaApiClient: MyNDLAApiClient = myndlaClient
      },
  )

  lazy val searchApi: searchapi.MainClass = searchapi.MainClass(
    new SearchApiProperties,
    p =>
      new searchapi.ComponentRegistry(p) {
        override implicit lazy val myndlaApiClient: MyNDLAApiClient       = myndlaClient
        override implicit lazy val frontpageApiClient: FrontpageApiClient =
          if (has(FrontpageApi)) InProcessFrontpageApiClient(frontpage)
          else new HttpFrontpageApiClient
        override implicit lazy val articleApiClient: searchapi.integration.ArticleApiClient =
          if (has(ArticleApi)) InProcessArticleDumpClient(article)
          else searchapi.integration.HttpArticleApiClient(props.ArticleApiUrl)
        override implicit lazy val draftApiClient: searchapi.integration.DraftApiClient =
          if (has(DraftApi)) InProcessDraftDumpClient(draft)
          else searchapi.integration.HttpDraftApiClient(props.DraftApiUrl)
        override implicit lazy val draftConceptApiClient: searchapi.integration.DraftConceptApiClient =
          if (has(ConceptApi)) InProcessDraftConceptDumpClient(concept)
          else searchapi.integration.HttpDraftConceptApiClient(props.ConceptApiUrl)
        override implicit lazy val learningPathApiClient: searchapi.integration.LearningPathApiClient =
          if (has(LearningpathApi)) InProcessLearningPathDumpClient(learningpath)
          else searchapi.integration.HttpLearningPathApiClient(props.LearningpathApiUrl)
      },
  )

  /** The enabled Scala applications (taxonomy-api runs separately, see [[TaxonomyLauncher]]). */
  lazy val mains: List[(MonolithApp, NdlaTapirMain[? <: TapirApplication[?]])] = MonolithApp
    .values
    .toList
    .filter(has)
    .flatMap {
      case ArticleApi      => Some(ArticleApi -> articleApi)
      case AudioApi        => Some(AudioApi -> audioApi)
      case ConceptApi      => Some(ConceptApi -> conceptApi)
      case DraftApi        => Some(DraftApi -> draftApi)
      case FrontpageApi    => Some(FrontpageApi -> frontpageApi)
      case ImageApi        => Some(ImageApi -> imageApi)
      case LearningpathApi => Some(LearningpathApi -> learningpathApi)
      case MyndlaApi       => Some(MyndlaApi -> myndlaApi)
      case OembedProxy     => Some(OembedProxy -> oembedProxy)
      case SearchApi       => Some(SearchApi -> searchApi)
      case TaxonomyApi     => None
    }
}
