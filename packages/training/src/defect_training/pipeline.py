"""Kubeflow Pipelines v2 definition for repeatable GPU training."""

import argparse
import os
from pathlib import Path
from typing import TypedDict

from kfp import compiler, dsl, kubernetes

# Keep the image configurable because the training image must contain CUDA,
# Unsloth, Transformers, and the package source.
DEFAULT_IMAGE = os.environ.get(
    "DEFECT_TRAINING_IMAGE",
    "ghcr.io/rh-ai-quickstart/manufacturing-defect-training:main",
)


class Toleration(TypedDict):
    """Kubernetes taint toleration fields accepted by the KFP SDK."""

    key: str
    operator: str
    value: str
    effect: str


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


def _make_training_pipeline(node_selectors: dict[str, str], tolerations: list[Toleration]):
    """Create a pipeline with optional cluster-specific scheduling settings."""

    @dsl.pipeline(name="manufacturing-defect-training")
    def training_pipeline(config_json: str):
        """Compile one non-cached GPU task for the selected model configuration."""

        task = train_component(config_json=config_json)
        kubernetes.set_image_pull_policy(task, "Always")
        task.set_accelerator_type("nvidia.com/gpu")
        task.set_accelerator_limit(1)
        for key, value in node_selectors.items():
            # Node labels are cluster-specific, so only apply selectors the
            # operator explicitly supplies at compile time.
            kubernetes.add_node_selector(task, label_key=key, label_value=value)
        for toleration in tolerations:
            kubernetes.add_toleration(task, **toleration)
        # Training is deliberately not cached: a new run must produce fresh
        # metrics and artifacts even when the config JSON is unchanged.
        task.set_caching_options(False)

    return training_pipeline


def _parse_node_selector(value: str) -> tuple[str, str]:
    """Parse a compile-time ``KEY=VALUE`` node selector."""

    key, separator, selector_value = value.partition("=")
    if not separator or not key or not selector_value:
        raise ValueError("node selector must use KEY=VALUE")
    return key, selector_value


def _parse_toleration(value: str) -> Toleration:
    """Parse comma-separated Kubernetes toleration fields."""

    fields = dict(item.split("=", 1) for item in value.split(",") if "=" in item)
    required = {"key", "operator", "value", "effect"}
    if set(fields) != required:
        raise ValueError("toleration must contain key, operator, value, and effect")
    return Toleration(
        key=fields["key"],
        operator=fields["operator"],
        value=fields["value"],
        effect=fields["effect"],
    )


def compile_pipeline(
    output: Path,
    node_selectors: dict[str, str] | None = None,
    tolerations: list[Toleration] | None = None,
) -> None:
    """Compile the pipeline with optional cluster scheduling constraints."""

    output.parent.mkdir(parents=True, exist_ok=True)
    compiler.Compiler().compile(
        pipeline_func=_make_training_pipeline(node_selectors or {}, tolerations or []),
        package_path=str(output),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compile the manufacturing defect KFP pipeline")
    parser.add_argument("--output", type=Path, default=Path("dist/manufacturing-defect-training.yaml"))
    parser.add_argument(
        "--node-selector",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="Optional cluster-specific node label; repeat for multiple labels",
    )
    parser.add_argument(
        "--toleration",
        action="append",
        default=[],
        metavar="KEY=VALUE,OPERATOR=VALUE,VALUE=VALUE,EFFECT=VALUE",
        help="Optional cluster-specific taint toleration; repeat as needed",
    )
    args = parser.parse_args()
    try:
        selectors = dict(_parse_node_selector(value) for value in args.node_selector)
        tolerations = [_parse_toleration(value) for value in args.toleration]
    except ValueError as error:
        parser.error(str(error))
    compile_pipeline(args.output, selectors, tolerations)
