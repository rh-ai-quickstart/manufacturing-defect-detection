from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ModelConfig(BaseModel):
    name: str = "unsloth/Qwen3.5-4B"
    max_seq_length: int = 2048
    load_in_4bit: bool = False
    lora_r: int = 16
    lora_alpha: int = 16
    lora_dropout: float = 0.0
    gradient_checkpointing: str | bool = "unsloth"


class DatasetConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dataset: str = "DefectSpectrum/Defect_Spectrum"
    revision: str = Field(min_length=40, max_length=40)
    name: str = "DS-MVTec"
    eval_fraction: float = 0.2


class TrainingArgs(BaseModel):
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
        if self.model.name not in {"unsloth/Qwen3.5-4B", "unsloth/Qwen3.5-0.8B"}:
            raise ValueError("model must be unsloth/Qwen3.5-4B or unsloth/Qwen3.5-0.8B")
        return self

    def training_values(self, output_path: Path) -> dict[str, object]:
        values = self.training.model_dump()
        values["seed"] = self.seed
        values["output_dir"] = str(output_path)
        return values
