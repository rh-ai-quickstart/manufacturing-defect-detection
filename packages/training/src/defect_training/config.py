from dataclasses import dataclass


@dataclass(frozen=True)
class TrainingConfig:
    """Configuration boundary for the future KFP training component."""

    model_id: str
    dataset_revision: str
