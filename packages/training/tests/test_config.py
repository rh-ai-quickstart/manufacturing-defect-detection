import pytest

from defect_training.config import DatasetConfig, ModelConfig, TrainingConfig


def test_training_config_preserves_model_and_dataset_revision() -> None:
    config = TrainingConfig(
        model=ModelConfig(name="unsloth/Qwen3.5-0.8B"),
        dataset=DatasetConfig(
            revision="a00e814d12595f394a819f34132f058457099f07",
        ),
    )

    assert config.model.name.endswith("Qwen3.5-0.8B")
    assert len(config.dataset.revision) == 40


def test_training_config_rejects_unsupported_model() -> None:
    with pytest.raises(ValueError, match="model must be"):
        TrainingConfig.model_validate(
            {
                "model": {"name": "unsupported/model"},
                "dataset": {"revision": "a00e814d12595f394a819f34132f058457099f07"},
            }
        )
