/**
 * Copyright (c) 2016-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ImageLine } from "@ndla/icons";
import { ImageMeta } from "@ndla/image-search";
import { getLicenseByAbbreviation } from "@ndla/licenses";
import { ListItemContent, ListItemHeading, ListItemRoot, Text } from "@ndla/primitives";
import { SafeLink } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import type { ImageMetaInformationV3DTO } from "@ndla/types-backend/image-api";
import { useQuery } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { EmbedConnectionDialog } from "../../../../components/HeaderWithLanguage/EmbedInformation/EmbedConnectionDialog";
import { licenseQuery } from "../../../../modules/draft/draftQueries";
import { routes } from "../../../../util/routeHelpers";
import type { ImageUsages } from "../../useImageUsages";
import { SearchContentWrapper } from "./SearchContentWrapper";
import { SearchListItemImage } from "./SearchListItemImage";

const LicenseText = styled("span", {
  base: {
    whiteSpace: "nowrap",
  },
});

const ActionsWrapper = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    alignItems: "flex-end",
    gap: "xxsmall",
  },
});

interface Props {
  image: ImageMetaInformationV3DTO;
  usages?: ImageUsages;
}

const SearchImage = ({ image, usages }: Props) => {
  const { t, i18n } = useTranslation();
  const { data: licenses } = useQuery(licenseQuery());
  const license = licenses && licenses.find((l) => image.copyright.license.license === l.license);

  return (
    <ListItemRoot data-testid="image-search-result">
      <SearchListItemImage
        src={image.image.imageUrl}
        alt={image.alttext.alttext}
        fallbackElement={<ImageLine />}
        sizes="240px"
        loading="lazy"
        fallbackWidth={240}
      />
      <ListItemContent>
        <SearchContentWrapper>
          <ListItemHeading asChild consumeCss>
            <SafeLink to={routes.image.edit(image.id, image.title.language)}>
              {image.title.title || t("imageSearch.noTitle")}
            </SafeLink>
          </ListItemHeading>
          <Text>{`${t("form.name.alttext")}: ${image.alttext.alttext}`}</Text>
          <ImageMeta
            contentType={image.image.contentType}
            fileSize={image.image.size}
            imageDimensions={image.image.dimensions}
            originalDate={image.image.originalDate}
            locale={i18n.language}
          />
        </SearchContentWrapper>
        <ActionsWrapper>
          {!!license && (
            <LicenseText>{getLicenseByAbbreviation(license.license, i18n.language).abbreviation}</LicenseText>
          )}
          {!!usages && <EmbedConnectionDialog type="image" articles={usages.articles} concepts={usages.concepts} />}
        </ActionsWrapper>
      </ListItemContent>
    </ListItemRoot>
  );
};

export default SearchImage;
