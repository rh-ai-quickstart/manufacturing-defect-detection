"""Validated configuration shared by local tooling and the KFP training job."""

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ModelConfig(BaseModel):
    """Model and adapter settings accepted by the two supported Qwen variants."""

    # Keep these defaults aligned with the reference trainer and the smallest
    # configuration that can run on the supported GPU profiles.
    name: str = "unsloth/Qwen3.5-4B"
    max_seq_length: int = 2048
    load_in_4bit: bool = False
    lora_r: int = 16
    lora_alpha: int = 16
    lora_dropout: float = 0.0
    gradient_checkpointing: str | bool = "unsloth"


class DatasetConfig(BaseModel):
    """Pinned Hugging Face dataset revision and evaluation split settings."""

    model_config = ConfigDict(extra="forbid")

    dataset: str = "DefectSpectrum/Defect_Spectrum"
    revision: str = Field(min_length=40, max_length=40)
    name: str = "DS-MVTec"
    eval_fraction: float = 0.2


class TrainingArgs(BaseModel):
    """Subset of Transformers training arguments exposed by the quickstart."""

    model_config = ConfigDict(extra="allow")

    per_device_train_batch_size: int = 8
    gradient_accumulation_steps: int = 4
    warmup_steps: int = 10
    max_steps: int = 60
    learning_rate: float = 2e-4
    lr_scheduler_type: str = "cosine"
    weight_decay: float = 0.01
    eval_strategy: str = "epoch"
    logging_steps: int = 10
    report_to: str | list[str] = "none"
    save_strategy: str = "epoch"


class TrainingConfig(BaseModel):
    """Complete configuration passed from a KFP pipeline into the trainer."""

    model_config = ConfigDict(extra="forbid")

    model: ModelConfig = Field(default_factory=ModelConfig)
    dataset: DatasetConfig
    output: Path = Path("outputs/model")
    merged_output: Path = Path("outputs/merged-model")
    seed: int = 3407
    merged_save_method: str = "merged_16bit"
    training: TrainingArgs = Field(default_factory=TrainingArgs)

    @model_validator(mode="after")
    def validate_model(self) -> "TrainingConfig":
        """Reject model IDs without a documented GPU sizing profile."""

        if self.model.name not in {"unsloth/Qwen3.5-4B", "unsloth/Qwen3.5-0.8B"}:
            raise ValueError("model must be unsloth/Qwen3.5-4B or unsloth/Qwen3.5-0.8B")
        return self

    def training_values(self, output_path: Path) -> dict[str, object]:
        """Convert validated settings into Transformers ``TrainingArguments`` values."""

        values = self.training.model_dump()
        values["seed"] = self.seed
        values["output_dir"] = str(output_path)
        return values
