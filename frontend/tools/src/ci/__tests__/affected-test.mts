/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { splitTasks, typesTasks } from "../affected.mts";

describe("splitTasks", () => {
  it("separates typescript generation from the other tasks", () => {
    const tasks = ["draft-api.test", "common.test.testForked", "draft-api.generateTypescript"];
    expect(splitTasks(tasks)).toEqual({ modules: ["common", "draft-api"], typesModules: ["draft-api"] });
  });

  it("drops anything that is not a plain module name", () => {
    expect(splitTasks(["[1/1] resolve", "a b.test", "search.test"])).toEqual({ modules: ["search"], typesModules: [] });
  });
});

describe("typesTasks", () => {
  it("joins the tasks the way Mill expects", () => {
    expect(typesTasks(["a", "b"])).toBe("a.generateTypescript + b.generateTypescript");
    expect(typesTasks([])).toBe("");
  });
});
