/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { DeleteBinLine, DownloadLine, UploadCloudLine } from "@ndla/icons";
import { ImageMeta } from "@ndla/image-search";
import {
  Button,
  FieldErrorMessage,
  FieldLabel,
  FieldRoot,
  FieldTextArea,
  FileUploadDropzone,
  FileUploadHiddenInput,
  FileUploadLabel,
  FileUploadRoot,
  FileUploadTrigger,
  Text,
} from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import type { ImageDimensionsDTO } from "@ndla/types-backend/image-api";
import { uniq } from "@ndla/util";
import { useQuery } from "@tanstack/react-query";
import { useField } from "formik";
import { useEffect, useMemo, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { FormField } from "../../../components/FormField";
import { FormContent } from "../../../components/FormikForm";
import { ALLOWED_IMAGE_FILE_TYPES, MAX_IMAGE_UPLOAD_SIZE } from "../../../constants";
import { auth0UsersQueryOptions } from "../../../modules/auth0/auth0Queries";
import { fetchOriginalImageFile } from "../../../modules/image/imageApi";
import { originalImageFileQueryOptions } from "../../../modules/image/imageQueries";
import formatDate from "../../../util/formatDate";
import { type MessageError, useMessages } from "../../Messages/MessagesProvider";
import type { OriginalFileFormValue } from "../imageTransformers";
import { translateFileError } from "./imageUtils";

const THUMBNAIL_WIDTH = 240;
// Keeps the file upload component empty, so `onFileAccept` only gets the files picked in each selection.
const NO_FILES: File[] = [];

const FileList = styled("ul", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "medium",
    listStyle: "none",
  },
});

const FileListItem = styled("li", {
  base: {
    display: "flex",
    gap: "medium",
    alignItems: "flex-start",
    paddingBlockEnd: "medium",
    borderBlockEnd: "1px solid",
    borderColor: "stroke.subtle",
    _last: {
      borderBlockEnd: "none",
    },
  },
});

const Thumbnail = styled("img", {
  base: {
    width: "surface.4xsmall",
    flexShrink: "0",
    objectFit: "contain",
    borderRadius: "xsmall",
    background: "surface.disabled.subtle",
  },
});

const ThumbnailPlaceholder = styled("div", {
  base: {
    width: "surface.4xsmall",
    aspectRatio: "4/3",
    flexShrink: "0",
    borderRadius: "xsmall",
    background: "surface.disabled.subtle",
  },
});

const FileDetails = styled("div", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xsmall",
    flex: "1",
    minWidth: "0",
  },
});

const FileActions = styled("div", {
  base: {
    display: "flex",
    gap: "xsmall",
    flexWrap: "wrap",
  },
});

/** Shows a blob through an object URL that is revoked when the blob changes or the thumbnail unmounts. */
const BlobThumbnail = ({ blob }: { blob: Blob }) => {
  const imgRef = useRef<HTMLImageElement>(null);
  useEffect(() => {
    const url = URL.createObjectURL(blob);
    if (imgRef.current) imgRef.current.src = url;
    return () => URL.revokeObjectURL(url);
  }, [blob]);
  return <Thumbnail ref={imgRef} alt="" />;
};

const useLocalDimensions = (file: File | undefined) => {
  const [dimensions, setDimensions] = useState<ImageDimensionsDTO | undefined>(undefined);
  useEffect(() => {
    if (!file || file.type === "image/svg+xml") return;
    let current = true;
    createImageBitmap(file)
      .then((bitmap) => {
        if (current) setDimensions({ width: bitmap.width, height: bitmap.height });
        bitmap.close();
      })
      .catch(() => undefined);
    return () => {
      current = false;
    };
  }, [file]);
  return dimensions;
};

const downloadOriginalFile = async (imageId: number, fileId: string, fileName: string) => {
  const blob = await fetchOriginalImageFile(imageId, fileId);
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = fileName;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 0);
};

interface OriginalFileItemProps {
  value: OriginalFileFormValue;
  index: number;
  imageId: number | undefined;
  language: string;
  userNames: Record<string, string>;
  onRemove: () => void;
}

const OriginalFileItem = ({ value, index, imageId, language, userNames, onRemove }: OriginalFileItemProps) => {
  const { t } = useTranslation();
  const { applicationError } = useMessages();
  const [downloading, setDownloading] = useState(false);
  const existing = value.type === "existing" ? value.original : undefined;
  const newFile = value.type === "new" ? value.file : undefined;

  const thumbnailQuery = useQuery({
    ...originalImageFileQueryOptions({ imageId: imageId ?? 0, fileId: existing?.id ?? "", width: THUMBNAIL_WIDTH }),
    enabled: !!imageId && !!existing,
  });
  const thumbnailBlob = newFile ?? thumbnailQuery.data;
  const localDimensions = useLocalDimensions(newFile);

  const fileName = existing?.fileName ?? newFile?.name ?? "";
  const uploadedBy = existing ? (userNames[existing.uploadedBy] ?? existing.uploadedBy) : undefined;

  const onDownload = async () => {
    if (!imageId || !existing) return;
    setDownloading(true);
    try {
      await downloadOriginalFile(imageId, existing.id, existing.fileName);
    } catch (error) {
      applicationError(error as MessageError);
    } finally {
      setDownloading(false);
    }
  };

  return (
    <FileListItem>
      {thumbnailBlob ? <BlobThumbnail blob={thumbnailBlob} /> : <ThumbnailPlaceholder />}
      <FileDetails>
        <Text fontWeight="bold">{fileName}</Text>
        <ImageMeta
          contentType={existing?.contentType ?? newFile?.type ?? ""}
          fileSize={existing?.size ?? newFile?.size ?? 0}
          imageDimensions={existing?.dimensions ?? localDimensions}
          locale={language}
        />
        <Text textStyle="body.small" color="text.subtle">
          {existing
            ? t("form.image.originalFiles.uploadedBy", { name: uploadedBy, date: formatDate(existing.uploaded) })
            : t("form.image.originalFiles.notSaved")}
        </Text>
        <FormField name={`originalFiles.${index}.note`}>
          {({ field }) => (
            <FieldRoot>
              <FieldLabel>{t("form.image.originalFiles.note")}</FieldLabel>
              <FieldTextArea placeholder={t("form.image.originalFiles.notePlaceholder")} {...field} />
            </FieldRoot>
          )}
        </FormField>
        <FileActions>
          {!!existing && !!imageId && (
            <Button variant="secondary" size="small" onClick={onDownload} loading={downloading}>
              <DownloadLine />
              {t("form.image.originalFiles.download")}
            </Button>
          )}
          <Button variant="danger" size="small" onClick={onRemove}>
            <DeleteBinLine />
            {t("form.image.originalFiles.remove")}
          </Button>
        </FileActions>
      </FileDetails>
    </FileListItem>
  );
};

interface Props {
  imageId: number | undefined;
  language: string;
}

export const ImageOriginalFiles = ({ imageId, language }: Props) => {
  const { t } = useTranslation();
  const [field, , helpers] = useField<OriginalFileFormValue[]>("originalFiles");
  const [fileErrors, setFileErrors] = useState<string[]>([]);

  const uploaderIds = useMemo(
    () => uniq(field.value.flatMap((value) => (value.type === "existing" ? [value.original.uploadedBy] : []))).sort(),
    [field.value],
  );
  const usersQuery = useQuery({
    ...auth0UsersQueryOptions({ uniqueUserIds: uploaderIds.join(",") }),
    enabled: uploaderIds.length > 0,
  });
  const userNames = useMemo(
    () => Object.fromEntries((usersQuery.data ?? []).map((user) => [user.app_metadata.ndla_id, user.name])),
    [usersQuery.data],
  );

  return (
    <FormContent>
      <Text>{t("form.image.originalFiles.description")}</Text>
      <FieldRoot invalid={fileErrors.length > 0}>
        <FileUploadRoot
          accept={ALLOWED_IMAGE_FILE_TYPES}
          maxFiles={Infinity}
          maxFileSize={MAX_IMAGE_UPLOAD_SIZE}
          acceptedFiles={NO_FILES}
          onFileAccept={(details) => {
            if (!details.files.length) return;
            setFileErrors([]);
            const added: OriginalFileFormValue[] = details.files.map((file) => ({
              type: "new",
              key: crypto.randomUUID(),
              file,
              note: "",
            }));
            helpers.setValue([...field.value, ...added]);
          }}
          onFileReject={(details) => {
            setFileErrors(
              details.files.map(
                (rejection) =>
                  `${rejection.file.name}: ${uniq(rejection.errors.map((error) => translateFileError(error, t))).join(", ")}`,
              ),
            );
          }}
        >
          <FileUploadDropzone>
            <FileUploadLabel>{t("form.image.originalFiles.uploadDescription")}</FileUploadLabel>
            <FileUploadTrigger asChild>
              <Button>
                <UploadCloudLine />
                {t("form.image.originalFiles.uploadButton")}
              </Button>
            </FileUploadTrigger>
          </FileUploadDropzone>
          <FileUploadHiddenInput />
        </FileUploadRoot>
        {fileErrors.map((error) => (
          <FieldErrorMessage key={error}>{error}</FieldErrorMessage>
        ))}
      </FieldRoot>
      {field.value.length > 0 && (
        <FileList aria-label={t("form.originalFilesSection")}>
          {field.value.map((value, index) => (
            <OriginalFileItem
              key={value.key}
              value={value}
              index={index}
              imageId={imageId}
              language={language}
              userNames={userNames}
              onRemove={() => helpers.setValue(field.value.filter((other) => other.key !== value.key))}
            />
          ))}
        </FileList>
      )}
    </FormContent>
  );
};
