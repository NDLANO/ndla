/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { LocaleType } from "../../interfaces";

export const STRATEGY_SLUG = "strategi";

export const strategyPdfUrl = "/static/strategi/ndla-strategi-2032.pdf";

interface Goal {
  label: string;
  title: string;
  points: string[];
  image: { src: string; width: number; height: number };
}

export interface StrategyContent {
  title: string;
  introduction: string;
  metaDescription: string;
  aboutNdla: string;
  teaser: { title: string; description: string };
  goals: { title: string; description: string; items: Goal[] };
  quote: { text: string; caption: string };
  callToAction: { title: string; description: string; linkText: string };
}

const goalImages = [
  { src: "/static/strategi/goal-1.webp", width: 800, height: 450 },
  { src: "/static/strategi/goal-2.webp", width: 800, height: 450 },
  { src: "/static/strategi/goal-3.webp", width: 800, height: 450 },
];

const nb: StrategyContent = {
  title: "Strategi 2032",
  introduction:
    "NDLA utvikler åpne digitale læremidler for videregående opplæring, på vegne av fylkeskommunene. Vår strategi mot 2032 bygger på tre hovedmål som skal forme framtidas læring. Vi styrker læreren, engasjerer elevene og utforsker ny teknologi i en trygg skolehverdag.",
  metaDescription: "NDLAs strategi mot 2032 bygger på tre hovedmål som skal forme framtidas læring.",
  aboutNdla: "Om NDLA",
  teaser: {
    title: "Om strategien",
    description:
      "NDLAs strategi tar utgangspunkt i vårt samfunnsoppdrag og gir klare og tydelige mål for hvordan vi skal løse dette i årene som kommer. I en verden preget av desinformasjon og utrygge kilder er tilgang til kvalitetssikret kunnskap viktigere enn noen gang. Målene i strategien skal sikre at NDLA utvikler seg til å bli en viktig aktør i utformingen av framtidas læring.",
  },
  goals: {
    title: "Tre mål for framtidas læring",
    description:
      "Disse målene skal vi strekke oss etter i videreutviklingen av NDLA som en trygg nasjonal læringsarena og støttespiller for læreren.",
    items: [
      {
        label: "Mål 1",
        title: "NDLA har åpne digitale læremidler som fremmer lærelyst og læring",
        points: [
          "NDLA har innhold av høy kvalitet som følger gjeldende læreplaner",
          "NDLA har et bredt og variert innhold for å nå flest mulig",
          "NDLA har flere modeller for å utvikle og tilby innhold",
        ],
        image: goalImages[0]!,
      },
      {
        label: "Mål 2",
        title: "NDLA støtter læreren i en kompleks skolehverdag",
        points: [
          "NDLAs innhold og tjenester skaper god pedagogisk bruk av digitale ressurser",
          "NDLA inspirerer lærere til å samarbeide, gjenbruke innhold og utvikle god praksis",
          "NDLA møter lærerne der de er",
          "NDLA bidrar til å utvikle fleksibel opplæring i videregående skole",
        ],
        image: goalImages[1]!,
      },
      {
        label: "Mål 3",
        title: "NDLA tar en aktiv rolle i å forme framtidas læring",
        points: [
          "NDLA utforsker og tar i bruk ny teknologi gjennom samarbeid med fagmiljø og skole",
          "NDLA bidrar til at lærere og elever bruker KI på måter som styrker læring",
          "NDLAs teknologi og tjenester utvikler læring, og er trygge i bruk",
        ],
        image: goalImages[2]!,
      },
    ],
  },
  quote: {
    text: "Et klart mål: å videreutvikle NDLA som en trygg nasjonal læringsarena og være den beste støttespilleren for læreren",
    caption: "NDLA strategi mot 2032",
  },
  callToAction: {
    title: "Vil du lære mer om strategien vår?",
    description:
      "Les representantskapets forord til strategien, og få et bredere innblikk i hvorfor NDLAs samfunnsoppdrag er viktigere enn noen gang.",
    linkText: "Last ned strategien mot 2032",
  },
};

const nn: StrategyContent = {
  title: "Strategi 2032",
  introduction:
    "NDLA utviklar opne digitale læremiddel for vidaregåande opplæring, på vegner av fylkeskommunane. Strategien vår mot 2032 byggjer på tre hovudmål som skal forme framtidas læring. Vi styrkjer læraren, engasjerer elevane og utforskar ny teknologi i ein trygg skulekvardag.",
  metaDescription: "Strategien til NDLA mot 2032 byggjer på tre hovudmål som skal forme framtidas læring.",
  aboutNdla: "Om NDLA",
  teaser: {
    title: "Om strategien",
    description:
      "Strategien til NDLA tek utgangspunkt i samfunnsoppdraget vårt og gir klare og tydelege mål for korleis vi skal løyse dette i åra som kjem. I ei verd prega av desinformasjon og utrygge kjelder er tilgang til kvalitetssikra kunnskap viktigare enn nokon gong. Måla i strategien skal sikre at NDLA utviklar seg til å bli ein viktig aktør i utforminga av framtidas læring.",
  },
  goals: {
    title: "Tre mål for framtidas læring",
    description:
      "Desse måla skal vi strekkje oss etter i vidareutviklinga av NDLA som ein trygg nasjonal læringsarena og støttespelar for læraren.",
    items: [
      {
        label: "Mål 1",
        title: "NDLA har opne digitale læremiddel som fremjar lærelyst og læring",
        points: [
          "NDLA har innhald av høg kvalitet som følgjer gjeldande læreplanar",
          "NDLA har eit breitt og variert innhald for å nå flest mogleg",
          "NDLA har fleire modellar for å utvikle og tilby innhald",
        ],
        image: goalImages[0]!,
      },
      {
        label: "Mål 2",
        title: "NDLA støttar læraren i ein kompleks skulekvardag",
        points: [
          "Innhaldet og tenestene til NDLA skaper god pedagogisk bruk av digitale ressursar",
          "NDLA inspirerer lærarar til å samarbeide, gjenbruke innhald og utvikle god praksis",
          "NDLA møter lærarane der dei er",
          "NDLA bidreg til å utvikle fleksibel opplæring i vidaregåande skule",
        ],
        image: goalImages[1]!,
      },
      {
        label: "Mål 3",
        title: "NDLA tek ei aktiv rolle i å forme framtidas læring",
        points: [
          "NDLA utforskar og tek i bruk ny teknologi gjennom samarbeid med fagmiljø og skule",
          "NDLA bidreg til at lærarar og elevar brukar KI på måtar som styrkjer læring",
          "Teknologien og tenestene til NDLA utviklar læring, og er trygge i bruk",
        ],
        image: goalImages[2]!,
      },
    ],
  },
  quote: {
    text: "Eit klart mål: å vidareutvikle NDLA som ein trygg nasjonal læringsarena og vere den beste støttespelaren for læraren",
    caption: "NDLA strategi mot 2032",
  },
  callToAction: {
    title: "Vil du lære meir om strategien vår?",
    description:
      "Les føreordet frå representantskapet til strategien, og få eit breiare innblikk i kvifor samfunnsoppdraget til NDLA er viktigare enn nokon gong.",
    linkText: "Last ned strategien mot 2032",
  },
};

const en: StrategyContent = {
  title: "Strategy 2032",
  introduction:
    "NDLA develops open digital learning resources for upper secondary education on behalf of the county authorities. Our strategy towards 2032 is built on three main goals that will shape the learning of the future. We strengthen teachers, engage students and explore new technology in a safe school day.",
  metaDescription:
    "NDLA's strategy towards 2032 is built on three main goals that will shape the learning of the future.",
  aboutNdla: "About NDLA",
  teaser: {
    title: "About the strategy",
    description:
      "NDLA's strategy is based on our mission to society and sets clear goals for how we will fulfil it in the years ahead. In a world marked by disinformation and unreliable sources, access to quality-assured knowledge is more important than ever. The goals of the strategy will ensure that NDLA becomes an important player in shaping the learning of the future.",
  },
  goals: {
    title: "Three goals for the learning of the future",
    description:
      "These are the goals we will strive for as we develop NDLA further as a safe national learning arena and a supporter of teachers.",
    items: [
      {
        label: "Goal 1",
        title: "NDLA offers open digital learning resources that promote motivation and learning",
        points: [
          "NDLA has high-quality content that follows the current curricula",
          "NDLA has broad and varied content to reach as many people as possible",
          "NDLA has several models for developing and providing content",
        ],
        image: goalImages[0]!,
      },
      {
        label: "Goal 2",
        title: "NDLA supports teachers in a complex school day",
        points: [
          "NDLA's content and services enable good pedagogical use of digital resources",
          "NDLA inspires teachers to collaborate, reuse content and develop good practice",
          "NDLA meets teachers where they are",
          "NDLA helps develop flexible upper secondary education",
        ],
        image: goalImages[1]!,
      },
      {
        label: "Goal 3",
        title: "NDLA takes an active role in shaping the learning of the future",
        points: [
          "NDLA explores and adopts new technology in collaboration with academic communities and schools",
          "NDLA helps teachers and students use AI in ways that strengthen learning",
          "NDLA's technology and services develop learning and are safe to use",
        ],
        image: goalImages[2]!,
      },
    ],
  },
  quote: {
    text: "A clear goal: to further develop NDLA as a safe national learning arena and the best supporter of teachers",
    caption: "NDLA strategy towards 2032",
  },
  callToAction: {
    title: "Want to learn more about our strategy?",
    description:
      "Read the Board of Representatives' foreword to the strategy, and gain a broader insight into why NDLA's mission to society is more important than ever.",
    linkText: "Download the strategy towards 2032",
  },
};

const strategyContent: Partial<Record<LocaleType, StrategyContent>> = { nb, nn, en };

export const getStrategyContent = (language: string): StrategyContent => strategyContent[language as LocaleType] ?? nb;
