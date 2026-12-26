/**
 * Copyright (c) 2016-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { resolveJsonOATS, resolveOATS } from "@ndla/shared/apiClient";
import type {
  paths,
  ImageMetaInformationV3DTO,
  UpdateImageMetaInformationDTO,
  SearchResultV3DTO,
  TagsSearchResultDTO,
  SearchParamsDTO,
  NewImageMetaInformationV2DTO,
  BulkUploadStartedDTO,
  ImageEditorsDTO,
  NewOriginalImageFileDTO,
  UpdateOriginalImageFileDTO,
} from "@ndla/types-backend/image-api";
import { createAuthClient, fetchAuthorized, apiResourceUrl } from "../../util/apiHelpers";
import { createFormData } from "../../util/formDataHelper";

const client = createAuthClient<paths>();

export interface NewOriginalImageFile {
  file: Blob;
  note?: string;
}

export interface OriginalImageFilesUpdate {
  /** The existing original files to keep. Leave out to keep all of them unchanged. */
  keep?: UpdateOriginalImageFileDTO[];
  added: NewOriginalImageFile[];
}

const toNewOriginalFileDTOs = (files: NewOriginalImageFile[]): NewOriginalImageFileDTO[] | undefined =>
  files.length ? files.map((file) => ({ note: file.note })) : undefined;

export const postImage = async (
  metadata: NewImageMetaInformationV2DTO,
  file: Blob,
  originalFiles: NewOriginalImageFile[] = [],
): Promise<ImageMetaInformationV3DTO> => {
  const res = await client.POST("/image-api/v3/images", {
    body: {
      metadata: { ...metadata, originalFiles: toNewOriginalFileDTOs(originalFiles) },
      file,
      originalFiles: originalFiles.map((originalFile) => originalFile.file),
    },
    bodySerializer(body) {
      return createFormData(body.file, body.metadata, body.originalFiles);
    },
  });

  return resolveJsonOATS(res);
};

export const fetchImage = (id: number | string, language?: string): Promise<ImageMetaInformationV3DTO> =>
  client
    .GET("/image-api/v3/images/{image_id}", {
      params: {
        path: {
          image_id: typeof id === "string" ? Number(id) : id,
        },
        query: {
          language,
        },
      },
    })
    .then((r) => resolveJsonOATS(r));

export const updateImage = async (
  id: number,
  metadata: UpdateImageMetaInformationDTO,
  file?: Blob | string,
  originalFiles?: OriginalImageFilesUpdate,
): Promise<ImageMetaInformationV3DTO> =>
  client
    .PATCH("/image-api/v3/images/{image_id}", {
      params: {
        path: {
          image_id: id,
        },
      },
      body: {
        metadata: {
          ...metadata,
          originalFiles: originalFiles?.keep,
          newOriginalFiles: toNewOriginalFileDTOs(originalFiles?.added ?? []),
        },
        file: file instanceof Blob ? file : undefined,
        originalFiles: originalFiles?.added.map((originalFile) => originalFile.file) ?? [],
      },
      bodySerializer(body) {
        return createFormData(body.file, body.metadata, body.originalFiles);
      },
    })
    .then((r) => resolveJsonOATS(r));

export const fetchOriginalImageFile = async (imageId: number, fileId: string, width?: number): Promise<Blob> =>
  client
    .GET("/image-api/v3/images/{image_id}/originals/{file_id}", {
      params: {
        path: {
          image_id: imageId,
          file_id: fileId,
        },
        query: {
          width,
        },
      },
      parseAs: "blob",
    })
    .then((r) => resolveJsonOATS(r));

export const postSearchImages = async (body: SearchParamsDTO): Promise<SearchResultV3DTO> =>
  client
    .POST("/image-api/v3/images/search", {
      body: body,
    })
    .then((r) => resolveJsonOATS(r));

export const deleteLanguageVersionImage = async (
  imageId: number,
  locale: string,
): Promise<ImageMetaInformationV3DTO | void> => {
  return client
    .DELETE("/image-api/v3/images/{image_id}/language/{language}", {
      params: {
        path: {
          image_id: imageId,
          language: locale,
        },
      },
    })
    .then((r) => resolveOATS(r));
};

export const fetchSearchTags = async (input: string, language: string): Promise<TagsSearchResultDTO> =>
  client
    .GET("/image-api/v3/images/tag-search", {
      params: {
        query: {
          query: input,
          language,
        },
      },
    })
    .then((r) => resolveJsonOATS(r));

export const cloneImage = async (imageId: number, file: Blob): Promise<ImageMetaInformationV3DTO> =>
  client
    .POST("/image-api/v3/images/{image_id}/copy", {
      body: {
        file,
      },
      bodySerializer(body) {
        return createFormData(body.file, undefined);
      },
      params: {
        path: {
          image_id: imageId,
        },
      },
    })
    .then((r) => resolveJsonOATS(r));

export interface BulkUploadImage {
  metadata: NewImageMetaInformationV2DTO;
  file: Blob;
}

export const bulkUploadImages = async (images: BulkUploadImage[]): Promise<BulkUploadStartedDTO> => {
  const res = await client.POST("/image-api/v1/bulk", {
    body: {
      metadatas: images.map((image) => image.metadata),
      files: images.map((image) => image.file),
    },
    bodySerializer() {
      const form = new FormData();
      images.forEach(({ metadata, file }) => {
        form.append("metadatas", JSON.stringify(metadata));
        form.append("files", file);
      });
      return form;
    },
  });

  return resolveJsonOATS(res);
};

export const getBulkUploadStatus = async (uploadId: string, signal: AbortSignal) => {
  return await fetchAuthorized(apiResourceUrl(`/image-api/v1/bulk/status/${uploadId}`), {
    signal,
    headers: {
      "Content-Type": "text/event-stream",
    },
  });
};

export const fetchImageEditors = async (): Promise<ImageEditorsDTO> =>
  client.GET("/image-api/v3/images/users/editors").then((r) => resolveJsonOATS(r));
