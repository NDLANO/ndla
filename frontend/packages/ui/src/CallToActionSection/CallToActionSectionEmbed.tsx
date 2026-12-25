/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ArrowRightLine, DownloadLine, MailLine, RssLine } from "@ndla/icons";
import { Button } from "@ndla/primitives";
import { SafeLinkButton } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import type { CallToActionSectionEmbedData, CallToActionSectionMetaData } from "@ndla/types-embed";
import parse from "html-react-parser";
import { getPossiblyRelativeUrl } from "../utils/relativeUrl";
import { CallToActionSection } from "./CallToActionSection";

const icons = {
  download: DownloadLine,
  mail: MailLine,
  rss: RssLine,
} satisfies Record<NonNullable<CallToActionSectionEmbedData["icon"]>, unknown>;

const StyledSafeLinkButton = styled(SafeLinkButton, {
  base: {
    color: "text.default",
    textStyle: "body.medium",
  },
});

const StyledButton = styled(Button, {
  base: {
    color: "text.default",
    textStyle: "body.medium",
  },
});

interface Props {
  embed: CallToActionSectionMetaData;
  path?: string;
}

export const CallToActionSectionEmbed = ({ embed, path }: Props) => {
  const { title, description, icon, url, urlText } = embed.embedData;
  const Icon = icon ? icons[icon] : undefined;
  const LinkIcon = icon === "download" ? DownloadLine : ArrowRightLine;
  const href = getPossiblyRelativeUrl(url, path);
  const linkContent = (
    <>
      {parse(urlText || url)}
      <LinkIcon />
    </>
  );

  return (
    <CallToActionSection
      title={parse(title)}
      description={description ? parse(description) : undefined}
      icon={Icon ? <Icon /> : undefined}
    >
      {icon === "download" ? (
        // A file, so a plain link: the router would treat a relative path as a page in the app.
        <StyledButton variant="link" asChild consumeCss>
          <a href={href} download>
            {linkContent}
          </a>
        </StyledButton>
      ) : (
        <StyledSafeLinkButton to={href} variant="link">
          {linkContent}
        </StyledSafeLinkButton>
      )}
    </CallToActionSection>
  );
};
