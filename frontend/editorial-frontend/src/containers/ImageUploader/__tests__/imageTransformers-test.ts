/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { OriginalImageFileDTO } from "@ndla/types-backend/image-api";
import { newOriginalFiles, type OriginalFileFormValue, originalFilesUpdate } from "../imageTransformers";

const original = (id: string, note?: string): OriginalImageFileDTO => ({
  id,
  fileName: `${id}.jpg`,
  size: 100,
  contentType: "image/jpeg",
  note,
  uploadedBy: "ndla124",
  uploaded: "2026-12-17T12:00:00Z",
  url: `https://api.test.ndla.no/image-api/v3/images/1/originals/${id}`,
});

const existing = (dto: OriginalImageFileDTO, note = dto.note ?? ""): OriginalFileFormValue => ({
  type: "existing",
  key: dto.id,
  original: dto,
  note,
});

const added = (name: string, note = ""): OriginalFileFormValue => ({
  type: "new",
  key: name,
  file: new File(["content"], name, { type: "image/png" }),
  note,
});

test("originalFilesUpdate leaves out the files to keep when nothing changed", () => {
  const first = original("a", "Uten tekst");
  const second = original("b");

  const update = originalFilesUpdate([existing(first), existing(second)], [first, second]);

  expect(update.keep).toBeUndefined();
  expect(update.added).toEqual([]);
});

test("originalFilesUpdate lists the files to keep when one is removed", () => {
  const first = original("a");
  const second = original("b");

  const update = originalFilesUpdate([existing(second)], [first, second]);

  expect(update.keep).toEqual([{ id: "b", note: undefined }]);
});

test("originalFilesUpdate lists the files to keep with trimmed notes when a note changes", () => {
  const first = original("a", "Gammel");

  const update = originalFilesUpdate([existing(first, "  Ny  ")], [first]);

  expect(update.keep).toEqual([{ id: "a", note: "Ny" }]);
});

test("originalFilesUpdate treats a cleared note as no note", () => {
  const first = original("a", "Gammel");

  const update = originalFilesUpdate([existing(first, "   ")], [first]);

  expect(update.keep).toEqual([{ id: "a", note: undefined }]);
});

test("originalFilesUpdate keeps new files apart from existing ones", () => {
  const first = original("a");
  const newFile = added("ny.png", "Uten KI-merking");

  const update = originalFilesUpdate([existing(first), newFile], [first]);

  expect(update.keep).toBeUndefined();
  expect(update.added).toHaveLength(1);
  expect(update.added[0]?.note).toBe("Uten KI-merking");
  expect(update.added[0]?.file).toBe(newFile.type === "new" ? newFile.file : undefined);
});

test("newOriginalFiles only returns files that are not uploaded yet", () => {
  const files = newOriginalFiles([existing(original("a")), added("en.png"), added("to.png", "Merknad")]);

  expect(files.map((file) => (file.file as File).name)).toEqual(["en.png", "to.png"]);
  expect(files.map((file) => file.note)).toEqual([undefined, "Merknad"]);
});
