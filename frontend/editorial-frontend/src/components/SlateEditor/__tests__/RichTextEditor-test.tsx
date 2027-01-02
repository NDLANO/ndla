/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { SlatePlugin } from "@ndla/editor";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { Formik } from "formik";
import { MemoryRouter } from "react-router";
import type { Descendant, Editor } from "slate";
import { learningResourcePlugins } from "../../../containers/ArticlePage/LearningResourcePage/components/learningResourcePlugins";
import { learningResourceRenderers } from "../../../containers/ArticlePage/LearningResourcePage/components/learningResourceRenderers";
import { SessionProvider } from "../../../containers/Session/SessionProvider";
import { blockContentToEditorValue } from "../../../util/articleContentConverter";
import { ToastProvider } from "../../ToastContext";
import RichTextEditor from "../RichTextEditor";

// jsdom doesn't implement isContentEditable, which Slate uses to find out if the focused element is part of the editor.
beforeEach(() => {
  Object.defineProperty(HTMLElement.prototype, "isContentEditable", {
    configurable: true,
    get() {
      return this.closest("[contenteditable]")?.getAttribute("contenteditable") === "true";
    },
  });
});

afterEach(() => {
  Reflect.deleteProperty(HTMLElement.prototype, "isContentEditable");
});

const focusEditor = async (value: Descendant[]) => {
  let editor: Editor | undefined;
  const captureEditor: SlatePlugin = (e) => (editor = e);
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <SessionProvider>
          <ToastProvider>
            <Formik initialValues={{}} onSubmit={() => {}}>
              <RichTextEditor
                value={value}
                onChange={() => {}}
                submitted={false}
                hideToolbar
                plugins={[...learningResourcePlugins, ...learningResourceRenderers, captureEditor]}
              />
            </Formik>
          </ToastProvider>
        </SessionProvider>
      </MemoryRouter>
    </QueryClientProvider>,
  );
  await act(async () => {
    fireEvent.focusIn(screen.getByRole("textbox"));
    await new Promise((resolve) => setTimeout(resolve));
  });
  return editor!;
};

describe("RichTextEditor focus", () => {
  test("places the caret in an empty editor", async () => {
    const editor = await focusEditor(blockContentToEditorValue("<section></section>"));
    const start = { path: [0, 0, 0], offset: 0 };
    expect(editor.selection).toEqual({ anchor: start, focus: start });
  });

  test.each([
    ["text", "<section><p>Tekst</p></section>"],
    ["only an image", '<section><ndlaembed data-resource="image" data-resource_id="1"></ndlaembed></section>'],
  ])("leaves the selection alone in an editor with %s", async (_, html) => {
    const editor = await focusEditor(blockContentToEditorValue(html));
    expect(editor.selection).toBeNull();
  });
});
