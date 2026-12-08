# Training Package

This package contains the GPU-side training code and the Kubeflow Pipelines v2 compiler. It deliberately has no web server: vLLM is the separately deployed inference service.

## Flow

1. `dataset.py` downloads the pinned DS-MVTec revision and emits the adapter-compatible `state`, `images`, `questions`, and `gold` fields. The adapter's train split is divided into train/eval subsets while its test split remains untouched.
2. `pipeline.py` wraps the training component in a KFP pipeline and applies the GPU node selector and NVIDIA toleration.
3. `kfp_runner.py` validates the JSON configuration, runs Unsloth's `DecisionTrainer` with PEFT, scores the untouched test split independently, and writes model and metrics artifacts to KFP-provided paths.

Run `make compile-training-pipeline` from the repository root to generate the pipeline package. The compiler applies only the standard GPU resource request by default. Cluster-specific labels or taints can be supplied without changing source code:

```bash
uv run --directory packages/training python -m defect_training.pipeline \
  --node-selector accelerator-pool=training \
  --toleration key=nvidia.com/gpu,operator=Equal,value=true,effect=NoSchedule
```

The actual training component requires the GPU image dependencies in the optional `gpu` dependency group. The `publish-training-image` workflow builds the CUDA image and publishes it as `ghcr.io/rh-ai-quickstart/manufacturing-defect-training:main`; `DEFECT_TRAINING_IMAGE` can override that image when compiling for another registry.
