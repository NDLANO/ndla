/**
 * Copyright (c) 2025-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { Bold, Italic, ListOrdered, ListUnordered } from "@ndla/icons";
import { styled } from "@ndla/styled-system/jsx";
import { useCallback, useEffect, useRef, type FocusEvent, type KeyboardEvent, type MouseEvent } from "react";
import { useTranslation } from "react-i18next";
import { HeadingToolbarSelect } from "../plugins/heading/HeadingToolbarSelect";
import { LinkToolbarButton } from "../plugins/link/LinkToolbarButton";
import { LINK_SHORTCUT } from "../plugins/link/linkUtils";
import { BULLETED_LIST_SHORTCUT, NUMBERED_LIST_SHORTCUT } from "../plugins/list/listShortcuts";
import { ListToolbarButton } from "../plugins/list/ListToolbarButton";
import { BOLD_SHORTCUT, ITALIC_SHORTCUT } from "../plugins/mark/markShortcuts";
import { MarkToolbarButton } from "../plugins/mark/MarkToolbarButton";
import { LanguageToolbarSelect } from "../plugins/span/LanguageToolbarSelect";
import type { RichTextEditorVariant } from "../RichTextEditor";

const ToolbarContainer = styled("div", {
  base: {
    display: "flex",
    gap: "3xsmall",
    padding: "3xsmall",
    borderTopRadius: "xsmall",
    borderColor: "stroke.subtle",
    backgroundColor: "surface.actionSubtle",
  },
  variants: {
    variant: {
      full: {
        border: "1px solid",
        borderBottom: "none",
      },
      simple: {
        margin: "[2px 2px 0]",
        borderTopRadius: "[calc(token(radii.xsmall) - 2px)]",
        borderBottom: "1px solid",
        borderColor: "stroke.subtle",
        backgroundColor: "surface.actionSubtle",
      },
    },
  },
});

const Separator = styled("span", {
  base: {
    borderLeft: "1px solid",
    borderColor: "stroke.subtle",
  },
});

const onMouseDown = (e: MouseEvent<HTMLDivElement>) => {
  if (e.target === e.currentTarget) e.preventDefault();
};

interface Props {
  variant?: RichTextEditorVariant;
  label?: string;
}

const getItems = (container: HTMLElement) =>
  Array.from(container.querySelectorAll<HTMLElement>("button:not([disabled], [hidden])")).filter(
    (el) => el.closest('[role="toolbar"]') === container,
  );

const syncTabIndex = (container: HTMLElement, active?: HTMLElement | null) => {
  const items = getItems(container);
  const current = active && items.includes(active) ? active : (items.find((el) => el.tabIndex === 0) ?? items[0]);
  items.forEach((el) => {
    const tabIndex = el === current ? 0 : -1;
    if (el.tabIndex !== tabIndex) el.tabIndex = tabIndex;
  });
};

export const RichTextToolbar = ({ variant = "full", label }: Props) => {
  const { t } = useTranslation();
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = ref.current;
    if (!container) return;
    syncTabIndex(container);
    const observer = new MutationObserver(() => syncTabIndex(container));
    observer.observe(container, {
      childList: true,
      subtree: true,
      attributes: true,
      attributeFilter: ["disabled", "hidden"],
    });
    return () => observer.disconnect();
  }, []);

  const onFocus = useCallback((e: FocusEvent<HTMLDivElement>) => {
    if (ref.current && e.target instanceof HTMLElement) syncTabIndex(ref.current, e.target);
  }, []);

  const onKeyDown = useCallback((e: KeyboardEvent<HTMLDivElement>) => {
    const container = ref.current;
    if (!container || !(e.target instanceof HTMLElement)) return;
    const items = getItems(container);
    const index = items.indexOf(e.target);
    if (index === -1 || e.target.getAttribute("aria-expanded") === "true") return;
    let next: number;
    if (e.key === "ArrowRight") next = (index + 1) % items.length;
    else if (e.key === "ArrowLeft") next = (index - 1 + items.length) % items.length;
    else if (e.key === "Home") next = 0;
    else if (e.key === "End") next = items.length - 1;
    else return;
    e.preventDefault();
    e.stopPropagation();
    items[next]?.focus();
  }, []);

  return (
    <ToolbarContainer
      ref={ref}
      variant={variant}
      onMouseDown={onMouseDown}
      role="toolbar"
      aria-orientation="horizontal"
      aria-label={label ? t("richTextEditor.toolbarFor", { label }) : t("richTextEditor.toolbar")}
      onFocus={onFocus}
      onKeyDownCapture={onKeyDown}
    >
      <MarkToolbarButton mark="bold" shortcut={BOLD_SHORTCUT}>
        <Bold />
      </MarkToolbarButton>
      <MarkToolbarButton mark="italic" shortcut={ITALIC_SHORTCUT}>
        <Italic />
      </MarkToolbarButton>
      {variant === "full" ? (
        <>
          <ListToolbarButton listType="bulleted-list" shortcut={BULLETED_LIST_SHORTCUT}>
            <ListUnordered />
          </ListToolbarButton>
          <ListToolbarButton listType="numbered-list" shortcut={NUMBERED_LIST_SHORTCUT}>
            <ListOrdered />
          </ListToolbarButton>
          <LinkToolbarButton shortcut={LINK_SHORTCUT} />
          <Separator />
          <HeadingToolbarSelect />
          <Separator />
        </>
      ) : null}
      <LanguageToolbarSelect />
    </ToolbarContainer>
  );
};
