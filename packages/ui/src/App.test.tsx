import { describe, expect, it } from "vitest";

import { App } from "./App";
import { normalizeDecision } from "./api";

describe("App scaffold", () => {
  it("exports the inference workflow entry point", () => {
    // This lightweight scaffold test avoids requiring a DOM test environment.
    expect(App).toBeTypeOf("function");
  });

  it("normalizes the native vLLM decision response", () => {
    expect(normalizeDecision({
      answers: { defect: { choice: "scratch", confidence: 0.8, probabilities: { good: 0.2, scratch: 0.8 } } },
    })).toEqual({ label: "scratch", confidence: 0.8, probabilities: { good: 0.2, scratch: 0.8 } });
  });
});
