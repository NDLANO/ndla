/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { QuoteSectionMetaData } from "@ndla/types-embed";
import parse from "html-react-parser";
import { QuoteSection } from "./QuoteSection";

interface Props {
  embed: QuoteSectionMetaData;
}

export const QuoteSectionEmbed = ({ embed }: Props) => {
  const { quote, language, caption } = embed.embedData;
  return (
    <QuoteSection quote={language ? <span lang={language}>{parse(quote)}</span> : parse(quote)} caption={caption} />
  );
};
