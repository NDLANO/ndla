/**
 * Copyright (c) 2017-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { render } from "@testing-library/react";
import { I18nextProvider } from "react-i18next";
import { StaticRouter } from "react-router";
import { initializeI18n } from "../../../server/locales/locales";
import { ErrorPage } from "../ErrorPage";

vi.mock("../../../config.ts", () => {
  return {
    default: {
      zendeskWidgetKey: "123",
      runtimeType: "test",
      defaultLocale: "nb",
    },
  };
});

// Masthead shows an anniversary logo in 2027. Pin the date so snapshots stay stable.
// TODO: Can be removed after 2027
beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(new Date("2026-06-01T12:00:00Z"));
});

afterEach(() => {
  vi.useRealTimers();
});

test("ErrorPage renderers correctly", () => {
  const i18n = initializeI18n("nb");
  const { asFragment } = render(
    <I18nextProvider i18n={i18n}>
      <StaticRouter location="">
        <ErrorPage />
      </StaticRouter>
    </I18nextProvider>,
  );

  expect(asFragment()).toMatchSnapshot();
});
