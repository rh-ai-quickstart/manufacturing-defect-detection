"""Kubeflow Pipelines v2 definition for repeatable GPU training."""

import argparse
import os
from pathlib import Path

from kfp import compiler, dsl, kubernetes

# Keep the image configurable because the training image must contain CUDA,
# Unsloth, Transformers, and the package source.
DEFAULT_IMAGE = os.environ.get("DEFECT_TRAINING_IMAGE", "quay.io/example/manufacturing-defect-training:latest")


@dsl.container_component
def train_component(
    config_json: str,
    model: dsl.Output[dsl.Model],
    merged_model: dsl.Output[dsl.Model],
    resolved_config: dsl.Output[dsl.Artifact],
    metrics: dsl.Output[dsl.Metrics],
):
    """Describe the container that turns a config into KFP model artifacts."""

    return dsl.ContainerSpec(
        image=DEFAULT_IMAGE,
        command=["python", "-m", "defect_training.kfp_runner"],
        args=["--config-json", config_json, model.path, merged_model.path, resolved_config.path, metrics.path],
    )


@dsl.pipeline(name="manufacturing-defect-training")
def training_pipeline(config_json: str):
    """Compile one non-cached GPU task for the selected model configuration."""

    task = train_component(config_json=config_json)
    kubernetes.set_image_pull_policy(task, "Always")
    task.set_accelerator_type("nvidia.com/gpu")
    task.set_accelerator_limit(1)
    kubernetes.add_toleration(
        task,
        key="nvidia.com/gpu",
        operator="Equal",
        value="true",
        effect="NoSchedule",
    )
    kubernetes.add_node_selector(task, label_key="gpu-pool-size", label_value="large")
    # Training is deliberately not cached: a new run must produce fresh
    # metrics and artifacts even when the config JSON is unchanged.
    task.set_caching_options(False)


def compile_pipeline(output: Path) -> None:
    """Compile the pipeline package consumed by RHOAI AI Pipelines."""

    output.parent.mkdir(parents=True, exist_ok=True)
    compiler.Compiler().compile(pipeline_func=training_pipeline, package_path=str(output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compile the manufacturing defect KFP pipeline")
    parser.add_argument("--output", type=Path, default=Path("dist/manufacturing-defect-training.yaml"))
    args = parser.parse_args()
    compile_pipeline(args.output)
