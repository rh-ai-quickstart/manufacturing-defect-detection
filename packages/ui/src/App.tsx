export function App() {
  return (
    <main>
      <p className="eyebrow">Manufacturing vision lab</p>
      <h1>Inspect a product image.</h1>
      <p className="lede">
        Train a decision model, load it into vLLM, and compare its defect choices against a real image.
      </p>
      <section className="steps" aria-label="Quickstart stages">
        <article>
          <span>01</span>
          <h2>Train</h2>
          <p>Run the Kubeflow pipeline with the model size your GPU can support.</p>
        </article>
        <article>
          <span>02</span>
          <h2>Serve</h2>
          <p>Stage the merged artifact and start the native vLLM decision endpoint.</p>
        </article>
        <article>
          <span>03</span>
          <h2>Inspect</h2>
          <p>Upload an image to see the selected label, confidence, and choice probabilities.</p>
        </article>
      </section>
    </main>
  );
}
