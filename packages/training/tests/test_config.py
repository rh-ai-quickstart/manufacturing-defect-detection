from defect_training.config import TrainingConfig


def test_training_config_preserves_model_and_dataset_revision() -> None:
    config = TrainingConfig(
        model_id="unsloth/Qwen3.5-0.8B",
        dataset_revision="a00e814d12595f394a819f34132f058457099f07",
    )

    assert config.model_id.endswith("Qwen3.5-0.8B")
    assert len(config.dataset_revision) == 40
