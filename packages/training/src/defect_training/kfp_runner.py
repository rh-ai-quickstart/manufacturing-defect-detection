"""KFP container entry point and GPU training implementation."""

import argparse
import json
from pathlib import Path

from .config import TrainingConfig


def main() -> None:
    """Resolve KFP artifact paths, run training, and write JSON metrics."""

    parser = argparse.ArgumentParser(description="Run decision-model training in a KFP component.")
    parser.add_argument("--config-json", required=True, help="Serialized TrainingConfig from the pipeline")
    parser.add_argument("model_path", help="KFP path for the adapter/checkpoint model artifact")
    parser.add_argument("merged_model_path", help="KFP path for the vLLM-ready merged model")
    parser.add_argument("resolved_config_path", help="KFP path for the resolved configuration artifact")
    parser.add_argument("metrics_path", help="KFP path for held-out and training metrics")
    args = parser.parse_args()
    config = TrainingConfig.model_validate_json(args.config_json)
    # KFP owns output paths; overriding local defaults prevents artifacts from
    # being written into the container filesystem instead of the artifact store.
    config = config.model_copy(update={"output": Path(args.model_path), "merged_output": Path(args.merged_model_path)})
    Path(args.resolved_config_path).write_text(config.model_dump_json(indent=2) + "\n", encoding="utf-8")
    metrics = train(config)
    Path(args.metrics_path).write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")


def train(config: TrainingConfig) -> dict[str, float]:
    """Fine tune and export a Clef-style decision model inside a GPU container.

    Unsloth and Transformers are imported inside the function intentionally:
    local validation can exercise configuration and pipeline compilation without
    installing the large CUDA-only training stack.
    """
    try:
        from transformers import TrainingArguments
        from unsloth import DecisionTrainer, FastDecisionModel
    except ImportError as exc:
        raise RuntimeError("Install the GPU training image dependencies before running KFP training") from exc

    from .dataset import load_defect_spectrum, split_training_rows

    # The adapter's train split is divided again for validation. Its separate
    # test split remains untouched so final metrics are genuinely held out.
    source_train_rows = load_defect_spectrum("train", config.dataset.revision)
    train_rows, eval_rows = split_training_rows(
        source_train_rows,
        eval_fraction=config.dataset.eval_fraction,
    )
    test_rows = load_defect_spectrum("test", config.dataset.revision)
    model, tokenizer = FastDecisionModel.from_pretrained(
        model_name=config.model.name,
        max_seq_length=config.model.max_seq_length,
        load_in_4bit=config.model.load_in_4bit,
    )
    train_items, train_report = FastDecisionModel.build_dataset(train_rows, tokenizer, model)
    eval_items, eval_report = FastDecisionModel.build_dataset(eval_rows, tokenizer, model)
    test_items, test_report = FastDecisionModel.build_dataset(test_rows, tokenizer, model)
    model = FastDecisionModel.get_peft_model(
        model,
        r=config.model.lora_r,
        lora_alpha=config.model.lora_alpha,
        lora_dropout=config.model.lora_dropout,
        use_gradient_checkpointing=config.model.gradient_checkpointing,
        random_state=config.seed,
    )
    trainer = DecisionTrainer(
        model=model,
        processing_class=tokenizer,
        train_dataset=train_items,
        eval_dataset=eval_items,
        args=TrainingArguments(**config.training_values(config.output)),
    )
    # The trainer owns PEFT updates and evaluation; the quickstart only wires
    # its inputs and persists the resulting artifacts.
    result = trainer.train()
    # Score the untouched adapter test split independently after fine tuning;
    # these metrics are not used to select checkpoints or tune the model.
    test_metrics = FastDecisionModel.evaluate(model, tokenizer, test_items)
    config.output.mkdir(parents=True, exist_ok=True)
    config.merged_output.mkdir(parents=True, exist_ok=True)
    model.save_pretrained_merged(config.merged_output, tokenizer, save_method=config.merged_save_method)
    tokenizer.save_pretrained(config.merged_output)
    metrics = {
        "train_items": float(len(train_items)),
        "eval_items": float(len(eval_items)),
        "test_items": float(len(test_items)),
        "skipped_items": float(train_report["skipped"] + eval_report["skipped"] + test_report["skipped"]),
    }
    metrics.update(
        {f"test_{name}": float(value) for name, value in test_metrics.items() if isinstance(value, (int, float))}
    )
    if result is not None and hasattr(result, "metrics"):
        metrics.update(
            {name: float(value) for name, value in result.metrics.items() if isinstance(value, (int, float))}
        )
    return metrics


if __name__ == "__main__":
    main()
