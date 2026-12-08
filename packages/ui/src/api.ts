/** Response data the UI needs from the native vLLM decision endpoint. */
export type DecisionResult = {
  label: string;
  confidence: number;
  probabilities: Record<string, number>;
};

type DecisionResponse = {
  answers?: {
    defect?: {
      choice?: string;
      confidence?: number;
      probabilities?: Record<string, number>;
    };
  };
};

/** Validate and flatten the nested response returned by /v1/systemone. */
export function normalizeDecision(response: DecisionResponse): DecisionResult {
  const decision = response.answers?.defect;
  if (!decision?.choice || decision.confidence === undefined || !decision.probabilities) {
    throw new Error("The model returned an incomplete decision response.");
  }
  return {
    label: decision.choice,
    confidence: decision.confidence,
    probabilities: decision.probabilities,
  };
}

async function imageDataUrl(file: File): Promise<string> {
  /** Convert the browser File into the data URL accepted by the model server. */
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result));
    reader.onerror = () => reject(new Error("Could not read the image."));
    reader.readAsDataURL(file);
  });
}

/** Send one product image and its product-specific choices to vLLM. */
export async function inferDefect(file: File, product: string, choices: string[]): Promise<DecisionResult> {
  const endpoint = window.__RUNTIME_CONFIG__?.vllmEndpoint || import.meta.env.VITE_VLLM_ENDPOINT || "http://localhost:8000";
  const model = window.__RUNTIME_CONFIG__?.vllmModel || import.meta.env.VITE_VLLM_MODEL || "decision-model";
  // The model server owns this API; no application backend is inserted between
  // the browser and vLLM, matching the approved architecture.
  const response = await fetch(`${endpoint}/v1/systemone`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      model,
      state: { product_name: product, prompt: "Inspect this product image." },
      images: [await imageDataUrl(file)],
      questions: {
        defect: {
          type: "choice",
          instructions: "Are any of the following defects present in this item?",
          criteria: Object.fromEntries(choices.map((choice) => [choice, null])),
        },
      },
    }),
  });
  if (!response.ok) throw new Error(`Inference request failed (${response.status}).`);
  return normalizeDecision(await response.json() as DecisionResponse);
}
