/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { breakpoints } from "@ndla/core";
import { Image } from "@ndla/primitives";
import type { ContactCardMetaData, ContactSectionMetaData } from "@ndla/types-embed";
import parse from "html-react-parser";
import type { ReactNode } from "react";
import { getPossiblyRelativeUrl } from "../utils/relativeUrl";
import { ContactCard } from "./ContactCard";
import { ContactSection } from "./ContactSection";

interface ContactSectionEmbedProps {
  embed: ContactSectionMetaData;
  children?: ReactNode;
}

export const ContactSectionEmbed = ({ embed, children }: ContactSectionEmbedProps) => (
  <ContactSection
    title={parse(embed.embedData.title)}
    description={embed.embedData.description ? parse(embed.embedData.description) : undefined}
    background={embed.embedData.background}
  >
    {children}
  </ContactSection>
);

interface ContactCardEmbedProps {
  embed: ContactCardMetaData;
  path?: string;
}

export const ContactCardEmbed = ({ embed, path }: ContactCardEmbedProps) => {
  const { embedData } = embed;
  const image = embed.status === "success" ? embed.data.image : undefined;

  return (
    <ContactCard
      name={embedData.name}
      jobTitle={embedData.jobTitle}
      email={embedData.email}
      description={embedData.description}
      url={embedData.url ? getPossiblyRelativeUrl(embedData.url, path) : undefined}
      image={
        image ? (
          <Image
            src={image.image.imageUrl}
            alt={embedData.alt ?? ""}
            variants={image.image.variants}
            sizes={`(min-width: ${breakpoints.desktop}) 344px, (min-width: ${breakpoints.tablet}) 50vw, 100vw`}
            width={image.image.dimensions?.width}
            height={image.image.dimensions?.height}
          />
        ) : undefined
      }
    />
  );
};
