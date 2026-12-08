import { useState } from "react";

import { inferDefect, type DecisionResult } from "./api";

const defaultChoices = "good,scratch,color,hole";

/** Primary three-stage experience: train, serve, then inspect an image. */
export function App() {
  const [image, setImage] = useState<File | null>(null);
  const [product, setProduct] = useState("bottle");
  const [choices, setChoices] = useState(defaultChoices);
  const [result, setResult] = useState<DecisionResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    /** Validate the form locally before making a request to the served model. */
    event.preventDefault();
    if (!image) {
      setError("Choose an image before running inference.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      // Keep request state in the UI so a slow GPU inference is visible and
      // duplicate submissions cannot be started accidentally.
      setResult(await inferDefect(image, product, choices.split(",").map((choice) => choice.trim()).filter(Boolean)));
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Inference failed.");
      setResult(null);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <header>
        <p className="eyebrow">Manufacturing vision lab</p>
        <h1>Inspect a product image.</h1>
        <p className="lede">Run the served decision model against a DS-MVTec example and see how it weighs each defect choice.</p>
      </header>
      <section className="workspace">
        <form onSubmit={submit}>
          <label>
            Product
            <input value={product} onChange={(event) => setProduct(event.target.value)} />
          </label>
          <label>
            Choices, comma separated
            <input value={choices} onChange={(event) => setChoices(event.target.value)} />
          </label>
          <label className="file-field">
            Image
            <input type="file" accept="image/*" onChange={(event) => setImage(event.target.files?.[0] ?? null)} />
          </label>
          <button disabled={loading} type="submit">
            {loading ? "Inspecting..." : "Run inference"}
          </button>
          {error && <p className="error" role="alert">{error}</p>}
        </form>
        <section className="result" aria-live="polite">
          {result ? (
            <>
              <p className="eyebrow">Decision</p>
              <div className="decision">
                <strong>{result.label}</strong>
                <span>{(result.confidence * 100).toFixed(1)}% confidence</span>
              </div>
              <div className="probabilities">
                {Object.entries(result.probabilities).map(([label, probability]) => (
                  <div className="probability" key={label}>
                    <div><span>{label}</span><span>{(probability * 100).toFixed(1)}%</span></div>
                    <div className="bar"><i style={{ width: `${probability * 100}%` }} /></div>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <p className="placeholder">Your selected label and probability profile will appear here.</p>
          )}
        </section>
      </section>
      <section className="steps" aria-label="Quickstart stages">
        <article><span>01</span><h2>Train</h2><p>Run the Kubeflow pipeline with the model size your GPU can support.</p></article>
        <article><span>02</span><h2>Serve</h2><p>Stage the merged artifact and start the native vLLM decision endpoint.</p></article>
        <article><span>03</span><h2>Inspect</h2><p>Upload an image to see the selected label, confidence, and choice probabilities.</p></article>
      </section>
    </main>
  );
}
