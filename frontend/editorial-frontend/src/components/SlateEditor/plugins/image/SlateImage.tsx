/**
 * Copyright (c) 2024-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Portal } from "@ark-ui/react/portal";
import { PencilFill, DeleteBinLine, LinkMedium } from "@ndla/icons";
import { DialogContent, DialogRoot, DialogTrigger, IconButton, Spinner } from "@ndla/primitives";
import { SafeLinkIconButton } from "@ndla/safelink";
import { styled } from "@ndla/styled-system/jsx";
import type { ImageMetaData } from "@ndla/types-embed";
import { EmbedWrapper, ImageEmbed } from "@ndla/ui";
import { useQuery } from "@tanstack/react-query";
import { useMemo } from "react";
import { useTranslation } from "react-i18next";
import { type Editor, Node, Path, Transforms } from "slate";
import { ReactEditor, type RenderElementProps, useSelected } from "slate-react";
import { imageMetaQueryOptions } from "../../../../modules/embed/queries";
import { useToast } from "../../../ToastContext";
import { useArticleLanguage } from "../../ArticleLanguageProvider";
import { useEditableElement } from "../../utils/useEditableElement";
import { StyledFigureButtons } from "../embed/FigureButtons";
import { useInImageSlider } from "../imageSlider/ImageSliderContext";
import { isImageSliderElement } from "../imageSlider/queries";
import { IMAGE_SLIDER_ASPECT_RATIO, insertSlide } from "../imageSlider/utils";
import ImageEmbedForm from "./ImageEmbedForm";
import type { ImageElement } from "./types";

interface Props extends RenderElementProps {
  element: ImageElement;
  editor: Editor;
  allowDecorative?: boolean;
}

const StyledEmbedWrapper = styled(EmbedWrapper, {
  base: {
    width: "full",
  },
  variants: {
    variant: {
      invalid: {
        "& figure": {
          outline: "2px solid",
          outlineColor: "stroke.error",
        },
      },
      selected: {
        "& figure": {
          outline: "2px solid",
          outlineColor: "stroke.default",
        },
      },
    },
    fullSize: {
      true: {
        display: "inline-block",
      },
    },
  },
});

const FigureButtons = styled(StyledFigureButtons, {
  base: {
    right: "xsmall",
    top: "xsmall",
    zIndex: "docked",
  },
});

const disableImageCache = (embed: ImageMetaData | undefined): ImageMetaData | undefined => {
  if (embed?.status !== "success") return embed;
  // NOTE: We add a query parameter to the imageUrl to avoid cache
  const urlObj = new URL(embed.data.image.imageUrl);
  urlObj.searchParams.set("ts", Date.now().toString());
  const newUrl = urlObj.toString();
  return {
    ...embed,
    data: {
      ...embed.data,
      image: {
        ...embed.data.image,
        imageUrl: newUrl,
      },
    },
  };
};

const SlateImage = ({ element, editor, attributes, children, allowDecorative = true }: Props) => {
  const { t } = useTranslation();
  const language = useArticleLanguage();
  const isSelected = useSelected();

  const toaster = useToast();
  const { handleRemove, handleEditingChange, handleSave, dialogProps } = useEditableElement(element, editor);

  const handleRemoveSlide = () => {
    const path = ReactEditor.findPath(editor, element);
    const sliderPath = Path.parent(path);
    const index = path[path.length - 1] ?? 0;
    const slide = structuredClone(element);
    const title = element.data?.alt?.trim();
    Transforms.removeNodes(editor, { at: path });
    toaster.create({
      description: title ? t("imageSliderForm.removed", { title }) : t("imageSliderForm.removedUntitled"),
      action: {
        label: t("imageSliderForm.undoRemove"),
        onClick: () => {
          if (Node.has(editor, sliderPath) && isImageSliderElement(Node.get(editor, sliderPath))) {
            insertSlide(editor, sliderPath, slide, index);
          }
        },
      },
    });
  };
  const inSlider = useInImageSlider();

  const imageEmbedQuery = useQuery({
    ...imageMetaQueryOptions(element.data?.resourceId ?? "", language),
    enabled: !!parseInt(element.data?.resourceId ?? ""),
  });

  const embed: ImageMetaData | undefined = useMemo(() => {
    if (!element.data || imageEmbedQuery.isLoading) return undefined;
    return {
      status: !!imageEmbedQuery.error || !imageEmbedQuery.data ? "error" : "success",
      data: imageEmbedQuery.data!,
      embedData: element.data,
      resource: "image",
    };
  }, [element.data, imageEmbedQuery.data, imageEmbedQuery.error, imageEmbedQuery.isLoading]);

  const embedWithoutCaching = useMemo(() => disableImageCache(embed), [embed]);

  if (imageEmbedQuery.isLoading || !embed || !embedWithoutCaching) {
    return (
      <StyledEmbedWrapper {...attributes} contentEditable={false} noClear>
        <Spinner />
        {children}
      </StyledEmbedWrapper>
    );
  }

  return (
    <DialogRoot {...dialogProps}>
      <StyledEmbedWrapper
        {...attributes}
        contentEditable={false}
        noClear
        variant={
          embed.embedData.isDecorative === "false" && !embed.embedData.alt
            ? "invalid"
            : isSelected && !inSlider
              ? "selected"
              : undefined
        }
        fullSize={embed.embedData.size === "full"}
      >
        <ImageEmbed embed={embedWithoutCaching}>
          <FigureButtons>
            <DialogTrigger asChild>
              <IconButton
                title={t("form.image.editImage")}
                aria-label={t("form.image.editImage")}
                variant="secondary"
                size="small"
              >
                <PencilFill />
              </IconButton>
            </DialogTrigger>
            <SafeLinkIconButton
              variant="secondary"
              size="small"
              to={`/media/image-upload/${embed.embedData.resourceId}/edit/${language}`}
              target="_blank"
              title={t("form.editOriginalImage")}
              aria-label={t("form.editOriginalImage")}
            >
              <LinkMedium />
            </SafeLinkIconButton>
            <IconButton
              title={t("form.image.removeImage")}
              aria-label={t("form.image.removeImage")}
              variant="danger"
              size="small"
              onClick={inSlider ? handleRemoveSlide : handleRemove}
              data-testid="remove-element"
            >
              <DeleteBinLine />
            </IconButton>
          </FigureButtons>
        </ImageEmbed>
        <Portal>
          <DialogContent>
            <ImageEmbedForm
              embed={embed.embedData}
              image={embed.status === "success" ? embed.data : undefined}
              onSave={(data) => handleSave({ data })}
              onClose={() => handleEditingChange(false)}
              language={language}
              allowDecorative={allowDecorative}
              lockedAspect={inSlider ? IMAGE_SLIDER_ASPECT_RATIO : undefined}
            />
          </DialogContent>
        </Portal>
        {children}
      </StyledEmbedWrapper>
    </DialogRoot>
  );
};
export default SlateImage;
