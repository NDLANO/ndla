/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { ApolloClient, ApolloLink, InMemoryCache } from "@apollo/client";
import { ApolloProvider } from "@apollo/client/react";
import { render, screen } from "@testing-library/react";
import { I18nextProvider } from "react-i18next";
import { createMemoryRouter, RouterProvider } from "react-router";
import { EMPTY } from "rxjs";
import { type RedirectInfo, RedirectContext } from "../components/RedirectContext";
import { PlainQuizPage } from "../containers/PlainQuizPage/PlainQuizPage";
import { FolderPrintPage } from "../containers/SharedFolderPage/FolderPrintPage";
import { SharedFolderPage } from "../containers/SharedFolderPage/SharedFolderPage";
import { QuizIframePage } from "../iframe/QuizIframePage";
import { initializeI18n } from "../server/locales/locales";

const invalidId = encodeURIComponent("90d7c62c-001f-42d4-88b9-0088004ef2a0' ORDER BY 1-- -");

test.each([
  ["folder/:folderId", `/folder/${invalidId}`, SharedFolderPage],
  ["folder/:folderId/print", `/folder/${invalidId}/print`, FolderPrintPage],
  ["quiz/:quizId", `/quiz/${invalidId}`, PlainQuizPage],
  ["quiz-iframe/:lang?/:quizId", `/quiz-iframe/nb/${invalidId}`, QuizIframePage],
])("%s returns 404 without calling the API for an invalid UUID", (path, url, Component) => {
  const redirect: RedirectInfo = {};
  const request = vi.fn(() => EMPTY);
  const client = new ApolloClient({
    cache: new InMemoryCache(),
    link: new ApolloLink(request),
    defaultOptions: {
      watchQuery: { errorPolicy: "all" },
      query: { errorPolicy: "all" },
      mutate: { errorPolicy: "all" },
    },
  });

  render(
    <RedirectContext value={(info) => Object.assign(redirect, info)}>
      <I18nextProvider i18n={initializeI18n("nb")}>
        <ApolloProvider client={client}>
          <RouterProvider router={createMemoryRouter([{ path, Component }], { initialEntries: [url] })} />
        </ApolloProvider>
      </I18nextProvider>
    </RedirectContext>,
  );

  expect(redirect.status).toBe(404);
  expect(screen.getByText("404")).toBeTruthy();
  expect(request).not.toHaveBeenCalled();
});
