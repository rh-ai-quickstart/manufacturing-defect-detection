# Inference UI

The UI is a React + TypeScript static application. It calls vLLM directly at `/v1/systemone`; there is intentionally no FastAPI proxy or application database.

## Request flow

1. The user chooses a product, image, and product-specific defect choices.
2. `api.ts` converts the image to a data URL and sends the decision request to vLLM.
3. The response is normalized into a selected label, confidence, and probability map.
4. `App.tsx` renders the selected decision and probability bars.

Set `VITE_VLLM_ENDPOINT` and `VITE_VLLM_MODEL` before running the UI. See the repository `.env.example` for the deployment-time configuration names.
