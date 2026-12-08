# Training Package

This package contains the GPU-side training code and the Kubeflow Pipelines v2 compiler. It deliberately has no web server: vLLM is the separately deployed inference service.

## Flow

1. `dataset.py` downloads the pinned DS-MVTec revision and emits the adapter-compatible `state`, `images`, `questions`, and `gold` fields.
2. `pipeline.py` wraps the training component in a KFP pipeline and applies the GPU node selector and NVIDIA toleration.
3. `kfp_runner.py` validates the JSON configuration, runs Unsloth's `DecisionTrainer` with PEFT, and writes model and metrics artifacts to KFP-provided paths.

Run `make compile-training-pipeline` from the repository root to generate the pipeline package. The actual training component requires the GPU image dependencies listed in the architecture spec.
