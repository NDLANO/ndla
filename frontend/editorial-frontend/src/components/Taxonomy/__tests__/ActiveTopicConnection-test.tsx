/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { deleteNodeConnection } from "../../../modules/nodes/nodeApi";
import IntlWrapper from "../../../util/__tests__/IntlWrapper";
import ActiveTopicConnection from "../ActiveTopicConnection";
import type { MinimalNodeChild } from "../types";

vi.mock("../../../modules/nodes/nodeApi", async (importOriginal) => ({
  ...(await importOriginal<typeof import("../../../modules/nodes/nodeApi")>()),
  deleteNodeConnection: vi.fn(),
}));

const node: MinimalNodeChild = {
  id: "urn:topic:1",
  connectionId: "urn:node-resource:1",
  relevanceId: "urn:relevance:core",
  isPrimary: false,
  path: "/subject:1/topic:1/resource:1",
  name: "Topic",
  breadcrumbs: ["Subject", "Topic"],
  nodeType: "RESOURCE",
  metadata: { visible: true },
};

const deferred = () => {
  let resolve!: () => void;
  const promise = new Promise<void>((r) => (resolve = r));
  return { promise, resolve };
};

describe("ActiveTopicConnection", () => {
  test("cannot delete the connection again until the placements are refetched", async () => {
    const user = userEvent.setup();
    const deleteRequest = deferred();
    const refetch = deferred();
    vi.mocked(deleteNodeConnection).mockReturnValue(deleteRequest.promise);
    const invalidatePlacements = vi.fn(() => refetch.promise);

    render(
      <MemoryRouter>
        <IntlWrapper>
          <QueryClientProvider client={new QueryClient()}>
            <ActiveTopicConnection
              node={node}
              type="resource"
              taxonomyVersion="default"
              invalidatePlacements={invalidatePlacements}
            />
          </QueryClientProvider>
        </IntlWrapper>
      </MemoryRouter>,
    );

    const removeButton = screen.getByRole("button", { name: "Fjern ressurs fra emne" });
    await user.click(removeButton);
    await user.click(await screen.findByRole("button", { name: "Slett" }));
    await waitFor(() => expect(screen.queryByRole("button", { name: "Slett" })).toBeNull());

    await user.click(removeButton);
    expect(screen.queryByRole("button", { name: "Slett" })).toBeNull();
    expect(removeButton.getAttribute("aria-disabled")).toBe("true");

    deleteRequest.resolve();
    await waitFor(() => expect(invalidatePlacements).toHaveBeenCalledTimes(1));
    expect(removeButton.getAttribute("aria-disabled")).toBe("true");

    refetch.resolve();
    await waitFor(() => expect(removeButton.getAttribute("aria-disabled")).toBeNull());
    expect(deleteNodeConnection).toHaveBeenCalledTimes(1);
    expect(deleteNodeConnection).toHaveBeenCalledWith(
      { id: node.connectionId, taxonomyVersion: "default" },
      expect.anything(),
    );
  });
});
