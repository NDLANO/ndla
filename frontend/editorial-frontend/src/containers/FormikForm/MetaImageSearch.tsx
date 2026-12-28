/**
 * Copyright (c) 2016-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Button, DialogTrigger, FieldsetLegend, FieldsetRoot } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import type { ImageMetaInformationV3DTO, NewImageMetaInformationV2DTO } from "@ndla/types-backend/image-api";
import { useFormikContext } from "formik";
import { useState, useEffect } from "react";
import { useTranslation } from "react-i18next";
import { ImageSearch } from "../../components/ImageSearch";
import { MetaImagePicker } from "../../components/MetaImagePicker";
import { type OriginalImageFilesUpdate, postImage, fetchImage } from "../../modules/image/imageApi";
import ImageForm from "../ImageUploader/components/ImageForm";
import MetaImageField from "./components/MetaImageField";

const StyledButton = styled(Button, {
  base: {
    width: "fit",
  },
});

interface Props {
  metaImageId: string;
  name: string;
  onImageLoad?: (width: number, height: number) => void;
  showRemoveButton: boolean;
  showCheckbox: boolean;
  checkboxAction?: (image: ImageMetaInformationV3DTO) => void;
  language?: string;
  podcastFriendly?: boolean;
  disableAltEditing?: boolean;
}

const MetaImageSearch = ({
  name,
  metaImageId,
  showRemoveButton,
  onImageLoad,
  showCheckbox,
  checkboxAction,
  language,
  podcastFriendly,
  disableAltEditing,
}: Props) => {
  const [image, setImage] = useState<ImageMetaInformationV3DTO | undefined>(undefined);
  const [prevMetaImageId, setPrevMetaImageId] = useState(metaImageId);

  const { t, i18n } = useTranslation();
  const { setFieldValue } = useFormikContext();

  if (metaImageId !== prevMetaImageId) {
    setPrevMetaImageId(metaImageId);
    if (!metaImageId) {
      setImage(undefined);
    }
  }

  useEffect(() => {
    if (metaImageId) {
      fetchImage(parseInt(metaImageId), language).then((image) => setImage(image));
    }
  }, [metaImageId, language]);

  const onImageSet = (image: ImageMetaInformationV3DTO) => {
    setImage(image);
    setFieldValue(name, image.id);
    setFieldValue("metaImageAlt", disableAltEditing ? "" : image.alttext.alttext.trim(), true);
  };

  const onImageRemove = () => {
    setImage(undefined);
    setFieldValue(name, null, true);
  };

  const onCreateImage = async (
    image: NewImageMetaInformationV2DTO,
    file: string | Blob | undefined,
    originalFiles: OriginalImageFilesUpdate,
    close: VoidFunction,
  ) => {
    let apiImage: ImageMetaInformationV3DTO;
    if (file instanceof Blob) {
      apiImage = await postImage(image, file, originalFiles.added);
    } else {
      throw new Error("Invalid state when creating / updating image");
    }
    close();
    onImageSet(apiImage);
  };

  return (
    <FieldsetRoot>
      <FieldsetLegend textStyle="label.medium">{t("form.metaImage.add")}</FieldsetLegend>
      <MetaImagePicker
        imageSearch={(close) => (
          <ImageSearch
            onImageSelect={(image) => {
              close();
              onImageSet(image);
            }}
            locale={language}
            showCheckbox={showCheckbox}
            checkboxAction={checkboxAction}
            searchParams={{ podcastFriendly: podcastFriendly }}
          />
        )}
        imageForm={(close) => (
          <ImageForm
            language={i18n.language}
            inDialog
            onSubmitFunc={(image, blob, originalFiles) => onCreateImage(image, blob, originalFiles, close)}
            closeDialog={close}
            translatedFieldsToNN={[]}
          />
        )}
      >
        {!image && (
          <DialogTrigger asChild>
            <StyledButton>{t("form.metaImage.add")}</StyledButton>
          </DialogTrigger>
        )}
      </MetaImagePicker>
      {!!image && (
        <MetaImageField
          image={image}
          onImageRemove={onImageRemove}
          showRemoveButton={showRemoveButton}
          onImageLoad={onImageLoad}
          disableAltEditing={disableAltEditing}
        />
      )}
    </FieldsetRoot>
  );
};

export default MetaImageSearch;
