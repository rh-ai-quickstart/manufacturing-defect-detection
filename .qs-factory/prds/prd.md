# Manufacturing Defect Detection

**Issue:** rh-ai-quickstart/ai-quickstart-contrib#83
**Slug:** manufacturing-defect-detection
**Date:** 2026-12-08
**Backlog check:** Unique; no matching issue was found. Proceeded with issue #83.

## Use case summary

This quickstart shows ML engineers how to fine tune a small vision-language decision model for multi-class manufacturing defect detection and deploy the resulting model on OpenShift AI. The example uses the `DefectSpectrum/Defect_Spectrum` DS-MVTec dataset, which covers products such as bottles, cables, and pills and labels examples as `good` or with a named defect such as `scratch`, `color`, or `hole`. The end-user experience has three steps: run training, load the trained model into vLLM, then use a UI to test an example image against the served model.

## User flows

### Training flow
1. The ML engineer starts the Kubeflow training pipeline.
2. The pipeline obtains and prepares the `DefectSpectrum/Defect_Spectrum` DS-MVTec dataset, or a replacement dataset in the supported format.
3. The ML engineer selects a base model based on available hardware: `unsloth/Qwen3.5-4B` when at least 10 GB of GPU memory is available, or `unsloth/Qwen3.5-0.8B` when approximately 2.5 GB is available.
4. Unsloth's `DecisionTrainer` trains the model using its default Clef-style decision head behavior, and PEFT fine tunes decision making.
5. The pipeline produces a model artifact and held-out evaluation results, including accuracy and per-class precision or recall.
6. The trained model is made available for deployment on OpenShift AI.

### Model serving flow
1. The user takes the trained model artifact produced by the Kubeflow pipeline.
2. The user selects the matching model-serving configuration based on the model variant and available GPU memory.
3. The user loads the artifact into vLLM on OpenShift AI.
4. The serving deployment exposes the model through the inference API used by the UI.

### Inference flow
1. The user loads an example image from the supported dataset or provides a compatible image in the UI.
2. The UI sends the image to the vLLM-backed inference service.
3. The model selects a label from the product-specific choices, such as a named defect or `good`.
4. The UI prominently highlights the selected label and confidence, and shows probabilities for every available choice, potentially as a horizontal bar chart.

## Data model

The primary training data is the `DefectSpectrum/Defect_Spectrum` DS-MVTec dataset hosted on Hugging Face. Each example contains an image of a product and a choice label: either `good` or a named defect. The dataset covers roughly a dozen product types, including bottles, cables, and pills.

The supported replacement dataset format follows the existing `DefectSpectrum` adapter. Each row contains:

- `state`: a JSON string with `product_name` and the prompt `Inspect this product image.`
- `images`: a list of objects containing an image `path`.
- `questions`: a JSON string describing the `defect` decision. The multi-class path uses a choice question with product-specific `criteria`; the adapter also supports a binary `noul` question for products with exactly two defect directories.
- `gold`: a JSON string containing the expected defect label, confidence, per-choice probabilities, and decision type.

The multi-class choice format is the intended quickstart path: each product's defect directories define the available choices, including `good` where present. Users may substitute another manufacturing dataset only when it follows this exact adapter-compatible format. The validated dataset revision and usage license must be recorded before implementation is complete.

The inference input is an image and product-specific choice context. The inference output contains the selected defect or `good` label, confidence, and probabilities across the available choices. The architecture phase should determine the persistence and model-artifact storage needed to support the Kubeflow pipeline and deployment; no additional persistent application data store is required by the stated use case.

The quickstart pins dataset revision `a00e814d12595f394a819f34132f058457099f07` and documents that the dataset is MIT licensed. The existing reference implementation and inference example are in `/Users/taagarwa/Documents/Projects/decision_model_trainer/`, including `hidden/defect_spectrum_inference.ipynb`.

## AI touchpoints

- **Capability:** Vision-language model fine tuning and multi-class visual defect classification.
- **Why:** The model learns to select the applicable defect or `good` label for a manufacturing image from a product-specific list of choices.
- **Training approach:** Use Unsloth's `DecisionTrainer`, including its default Clef-style decision head behavior, together with PEFT.
- **Base model options:** `unsloth/Qwen3.5-4B` or `unsloth/Qwen3.5-0.8B`, selected according to available GPU hardware.
- **Inference:** Serve the fine-tuned model through vLLM and expose it to the UI through an inference API.
- **Model considerations:** GPU resources are required for training and inference. `unsloth/Qwen3.5-4B` requires at least 10 GB of GPU memory to train and serve. `unsloth/Qwen3.5-0.8B` requires approximately one quarter of that, or about 2.5 GB. These values are hardware guidance for model selection and should be validated in the target deployment.

## Deploy target

- **Primary:** OpenShift AI.
- **Secondary:** None required; local development is not currently in scope.
- **GPU:** Required. The user selects `unsloth/Qwen3.5-4B` with at least 10 GB of GPU memory or `unsloth/Qwen3.5-0.8B` with approximately 2.5 GB, subject to validation in the target deployment.
- **Scale:** No concurrency or throughput expectation is specified.
- **Training:** Run as a Kubeflow pipeline.
- **Serving:** The inference service will use vLLM and be exercised through a UI.

## Constraints and non-goals

- The quickstart must demonstrate fine tuning, model serving, and inference.
- The initial example should use the public Defect Spectrum DS-MVTec dataset.
- User-provided replacement datasets are supported only when they match an explicitly supported format.
- The quickstart should pin the validated dataset revision and document its usage license. Users are responsible for verifying rights for replacement datasets.
- Training on datasets that do not match the supported format is out of scope.
- No concurrency or production-scale deployment target is promised.
- Defect localization and automated factory integration are out of scope.
- The existing trainer repository is an implementation reference, not a deployment dependency of the quickstart.

## Open questions (if any)

None.
