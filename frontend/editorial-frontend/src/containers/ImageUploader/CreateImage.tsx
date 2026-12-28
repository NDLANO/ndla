/**
 * Copyright (c) 2019-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { PageContent } from "@ndla/primitives";
import type { ImageMetaInformationV3DTO, NewImageMetaInformationV2DTO } from "@ndla/types-backend/image-api";
import { useTranslation } from "react-i18next";
import { NynorskTranslateProvider } from "../../components/NynorskTranslateProvider";
import { type OriginalImageFilesUpdate, postImage } from "../../modules/image/imageApi";
import { useLocaleNavigate } from "../../util/localePath";
import { toEditImage } from "../../util/routeHelpers";
import PrivateRoute from "../PrivateRoute/PrivateRoute";
import ImageForm from "./components/ImageForm";

interface Props {
  editingArticle?: boolean;
  onImageCreated?: (image: ImageMetaInformationV3DTO) => void;
  closeDialog?: () => void;
  inDialog?: boolean;
}

const Component = () => <PrivateRoute component={<CreateImagePage />} />;

export const CreateImagePage = () => {
  return (
    <NynorskTranslateProvider>
      <PageContent>
        <CreateImage />
      </PageContent>
    </NynorskTranslateProvider>
  );
};

export const CreateImage = ({ editingArticle, onImageCreated, inDialog, closeDialog }: Props) => {
  const { i18n } = useTranslation();
  const locale = i18n.language;
  const navigate = useLocaleNavigate();

  const onCreateImage = async (
    imageMetadata: NewImageMetaInformationV2DTO,
    image: string | Blob,
    originalFiles: OriginalImageFilesUpdate,
  ) => {
    if (image instanceof Blob) {
      const createdImage = await postImage(imageMetadata, image, originalFiles.added);
      onImageCreated?.(createdImage);
      if (!editingArticle && createdImage.id) {
        navigate(toEditImage(createdImage.id, imageMetadata.language), { state: { isNewlyCreated: true } });
      }
    }
  };

  return (
    <ImageForm
      language={locale}
      inDialog={inDialog}
      onSubmitFunc={onCreateImage}
      closeDialog={closeDialog}
      translatedFieldsToNN={[]}
    />
  );
};

export default Component;
