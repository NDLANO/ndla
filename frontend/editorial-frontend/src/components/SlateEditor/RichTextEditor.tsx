/**
 * Copyright (c) 2016-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { LoggerManager, type SlatePlugin, useCreateSlate } from "@ndla/editor";
import { styled } from "@ndla/styled-system/jsx";
import { useFormikContext } from "formik";
import {
  useCallback,
  useEffect,
  useRef,
  type JSX,
  type DragEvent,
  type FocusEvent,
  type KeyboardEvent,
  type ReactNode,
} from "react";
import { type Descendant, type Editor, Node, Transforms } from "slate";
import { Slate, type RenderElementProps, type RenderLeafProps, ReactEditor } from "slate-react";
import type { EditableProps } from "slate-react/dist/components/editable";
import "../DisplayEmbed/helpers/h5pResizer";
import type { ArticleFormType } from "../../containers/FormikForm/articleFormHooks";
import type { FormikStatus } from "../../interfaces";
import { ArticleLanguageProvider } from "./ArticleLanguageProvider";
import { FieldEditable } from "./FieldEditable";
import { nativeOnDragOver, nativeOnDragStart, nativeOnDrop } from "./plugins/DND/nativeDnd";
import { SlateDndContext } from "./plugins/DND/SlateDndContext";
import { onBlockShortcutKeyDown, SlateToolbar } from "./plugins/toolbar";
import { reinitializeWithSelection } from "./utils/reinitializeWithSelection";

const StyledSlateWrapper = styled("div", {
  base: {
    position: "relative",
    "& [data-slate-editor]": {
      outline: "none",
    },
  },
});

const StyledEditable = styled(FieldEditable, {}, { baseComponent: true });

export interface RichTextEditorProps extends Omit<EditableProps, "value" | "onChange" | "onKeyDown"> {
  value: Descendant[];
  onChange: (descendant: Descendant[]) => void;
  placeholder?: string;
  plugins?: SlatePlugin[];
  submitted: boolean;
  language?: string;
  blockPicker?: ReactNode;
  testId?: string;
  hideToolbar?: boolean;
  receiveInitialFocus?: boolean;
  noArticleStyling?: boolean;
  onInitialNormalized?: (value: Descendant[]) => void;
  renderInvalidElement?: (props: RenderElementProps & { editor: Editor }) => JSX.Element;
  editorId?: string;
}

const RichTextEditor = ({
  placeholder,
  plugins,
  value,
  onChange,
  submitted,
  language,
  blockPicker,
  testId = "slate-editor",
  hideToolbar,
  receiveInitialFocus,
  noArticleStyling,
  editorId,
  onInitialNormalized,
  renderInvalidElement,
  ...rest
}: RichTextEditorProps) => {
  const editor = useCreateSlate({
    plugins: plugins,
    value,
    logger: new LoggerManager({ debug: true }),
    shouldNormalize: true,
    onInitialNormalized,
  });
  const prevSubmitted = useRef(submitted);

  const { status, setStatus } = useFormikContext<ArticleFormType>();

  useEffect(() => {
    if (receiveInitialFocus) {
      ReactEditor.focus(editor);
    }
  }, [editor, receiveInitialFocus]);

  useEffect(() => {
    // TODO: Add better logic for refreshing editors when values are changed/set outside of editor scope
    // When form is submitted or form content has been revert to a previous version, the editor has to be reinitialized.
    if (
      (!submitted && prevSubmitted.current) ||
      status?.status === "revertVersion" ||
      (editorId && status?.status === editorId)
    ) {
      if (reinitializeWithSelection(editor, { value, shouldNormalize: true, onInitialNormalized })) {
        ReactEditor.focus(editor);
      }
      if (status?.status === "revertVersion") {
        setStatus((prevStatus: FormikStatus) => ({
          ...prevStatus,
          status: undefined,
        }));
      }
    }
    prevSubmitted.current = submitted;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [status, submitted]);

  const renderElement = useCallback((renderProps: RenderElementProps) => {
    const { attributes, children } = renderProps;
    if (editor.renderElement) {
      const ret = editor.renderElement(renderProps);
      if (ret) {
        return ret;
      }
    }
    return renderInvalidElement?.({ ...renderProps, editor }) ?? <p {...attributes}>{children}</p>;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const renderLeaf = useCallback((renderProps: RenderLeafProps) => {
    const { attributes, children } = renderProps;
    if (editor.renderLeaf) {
      const ret = editor.renderLeaf?.(renderProps);
      if (ret) {
        return ret;
      }
    }
    return <span {...attributes}>{children}</span>;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const onDragStart = useCallback((e: DragEvent<HTMLDivElement>) => nativeOnDragStart(editor, e), [editor]);
  const onDrop = useCallback((e: DragEvent<HTMLDivElement>) => nativeOnDrop(editor, e), [editor]);
  const { onFocus: onFocusProp } = rest;
  const onFocus = useCallback(
    (event: FocusEvent<HTMLDivElement>) => {
      onFocusProp?.(event);
      // Focusing an empty editor doesn't always create a DOM selection, in which case no caret is shown.
      // Editors with content are left alone. Clicking an image there also gives focus without a selection, and selecting
      // the start of the editor would scroll the image away before the click is done.
      if (editor.selection || ReactEditor.isReadOnly(editor)) return;
      const [firstText, secondText] = Node.texts(editor);
      if (!firstText || secondText || firstText[0].text) return;
      Transforms.select(editor, { path: firstText[1], offset: 0 });
    },
    [editor, onFocusProp],
  );
  const onKeyDown = useCallback(
    (e: KeyboardEvent<HTMLDivElement>) => {
      // Must run before the plugins' keydown handlers, which may consume backspace themselves.
      if (onBlockShortcutKeyDown(editor, e)) return;
      editor.onKeyDown(e);
    },
    [editor],
  );

  return (
    <article className={noArticleStyling ? undefined : "ndla-article"}>
      <ArticleLanguageProvider language={language}>
        <StyledSlateWrapper data-testid={testId} data-slate-wrapper="">
          <Slate editor={editor} initialValue={editor.children} onChange={onChange}>
            <SlateToolbar hideToolbar={hideToolbar} />
            {blockPicker}
            <SlateDndContext editor={editor}>
              <StyledEditable
                {...rest}
                onFocus={onFocus}
                onKeyDown={onKeyDown}
                placeholder={placeholder}
                renderElement={renderElement}
                renderLeaf={renderLeaf}
                readOnly={submitted}
                onDragStart={onDragStart}
                onDragOver={nativeOnDragOver}
                onDrop={onDrop}
              />
            </SlateDndContext>
          </Slate>
        </StyledSlateWrapper>
      </ArticleLanguageProvider>
    </article>
  );
};

export default RichTextEditor;
