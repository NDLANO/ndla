/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { DeleteBinLine, PencilFill } from "@ndla/icons";
import { DialogTrigger, IconButton } from "@ndla/primitives";
import { css } from "@ndla/styled-system/css";
import type { MouseEvent, ReactNode } from "react";
import { StyledFigureButtons } from "../embed/FigureButtons";

export const sectionBlockClass = css({
  position: "relative",
  outline: "1px dashed",
  outlineColor: "stroke.subtle",
  outlineOffset: "[-1px]",
});

export const preventLinkNavigation = (event: MouseEvent) => {
  if (event.target instanceof Element && event.target.closest("a")) {
    event.preventDefault();
  }
};

interface Props {
  editLabel: string;
  deleteLabel: string;
  testId: string;
  onRemove: () => void;
  children?: ReactNode;
}

export const SectionBlockButtons = ({ editLabel, deleteLabel, testId, onRemove, children }: Props) => (
  <StyledFigureButtons data-white={true} contentEditable={false}>
    {children}
    <DialogTrigger asChild>
      <IconButton
        size="small"
        variant="secondary"
        aria-label={editLabel}
        title={editLabel}
        data-testid={`edit-${testId}`}
      >
        <PencilFill />
      </IconButton>
    </DialogTrigger>
    <IconButton
      size="small"
      variant="danger"
      aria-label={deleteLabel}
      title={deleteLabel}
      data-testid={`remove-${testId}`}
      onClick={onRemove}
    >
      <DeleteBinLine />
    </IconButton>
  </StyledFigureButtons>
);
