/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Draggable } from "@ndla/icons";
import { Text } from "@ndla/primitives";
import { styled } from "@ndla/styled-system/jsx";
import type { ImageEmbedData } from "@ndla/types-embed";
import { useQuery } from "@tanstack/react-query";
import { useMemo } from "react";
import { useTranslation } from "react-i18next";
import { type Editor, Transforms } from "slate";
import { ReactEditor } from "slate-react";
import config from "../../../../config";
import { imageMetaQueryOptions } from "../../../../modules/embed/queries";
import DndList from "../../../DndList";
import { DragHandle } from "../../../DraggableItem";
import { getCrop } from "../image/imageEditorUtil";
import { isImageElement } from "../image/queries";
import type { ImageElement } from "../image/types";
import type { ImageSliderElement } from "./types";

const List = styled("ul", {
  base: {
    display: "flex",
    flexDirection: "column",
    gap: "xsmall",
    margin: "0",
    padding: "0",
  },
});

const Card = styled("div", {
  base: {
    display: "flex",
    flex: "1",
    alignItems: "center",
    gap: "small",
    minWidth: "0",
    padding: "xsmall",
    background: "background.default",
    boxShadow: "xsmall",
  },
});

const Thumbnail = styled("img", {
  base: {
    width: "[64px]",
    height: "[48px]",
    objectFit: "cover",
    flexShrink: "0",
  },
});

const Title = styled("div", {
  base: {
    flex: "1",
    minWidth: "0",
    overflow: "hidden",
    textOverflow: "ellipsis",
    whiteSpace: "nowrap",
  },
});

const getThumbnailUrl = (data: ImageEmbedData, language: string) => {
  const crop = getCrop(data);
  return `${config.ndlaApiUrl}/image-api/raw/id/${data.resourceId}?width=128&language=${language}${crop ? `&${crop}` : ""}`;
};

interface SlideProps {
  slide: ImageElement;
  language: string;
}

const Slide = ({ slide, language }: SlideProps) => {
  const { t } = useTranslation();
  const imageQuery = useQuery({
    ...imageMetaQueryOptions(slide.data?.resourceId ?? "", language),
    enabled: !!parseInt(slide.data?.resourceId ?? ""),
  });
  const title = slide.data?.alt?.trim() || imageQuery.data?.title.title.trim();

  return (
    <Card>
      {!!slide.data && <Thumbnail src={getThumbnailUrl(slide.data, language)} alt="" />}
      <Title>
        <Text textStyle="body.large">{title}</Text>
      </Title>
      <Text textStyle="label.small" color="text.subtle">
        {t("imageSliderForm.imageType")}
      </Text>
    </Card>
  );
};

interface Props {
  editor: Editor;
  element: ImageSliderElement;
  language: string;
}

export const ImageSliderReorderList = ({ editor, element, language }: Props) => {
  const { t } = useTranslation();
  const items = useMemo(
    () =>
      element.children
        .filter(isImageElement)
        .map((slide, index) => ({ id: "id" in slide && slide.id ? slide.id : `slide-${index}`, slide })),
    [element.children],
  );

  return (
    <List>
      <DndList
        items={items}
        onDragEnd={({ from, to }) => {
          const path = ReactEditor.findPath(editor, element);
          Transforms.moveNodes(editor, { at: path.concat(from), to: path.concat(to) });
        }}
        dragHandle={
          <DragHandle aria-label={t("imageSliderForm.changeOrder")} title={t("imageSliderForm.changeOrder")}>
            <Draggable />
          </DragHandle>
        }
        renderItem={({ slide }) => <Slide slide={slide as ImageElement} language={language} />}
      />
    </List>
  );
};
