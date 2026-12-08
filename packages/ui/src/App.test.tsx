import { describe, expect, it } from "vitest";

import { App } from "./App";

describe("App scaffold", () => {
  it("exports the inference workflow entry point", () => {
    expect(App).toBeTypeOf("function");
  });
});
