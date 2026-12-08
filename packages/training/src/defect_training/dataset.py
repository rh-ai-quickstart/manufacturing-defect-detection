"""Defect Spectrum adapter used by both training and held-out evaluation."""

import json
import random
from pathlib import Path
from typing import Any

from huggingface_hub import snapshot_download  # pyright: ignore[reportUnknownVariableType]

DATASET_ID = "DefectSpectrum/Defect_Spectrum"
DATASET_REVISION = "a00e814d12595f394a819f34132f058457099f07"


def _row(product: str, defect: str, choices: list[str], image: Path) -> dict[str, str | list[dict[str, str]]]:
    """Build one row in the schema consumed by Unsloth's decision trainer."""

    state = {"product_name": product, "prompt": "Inspect this product image."}
    questions = {
        "defect": {
            "type": "choice",
            "instructions": "Are any of the following defects present in this item?",
            "criteria": choices,
        }
    }
    gold = {
        "defect": {
            "confidence": 1.0,
            "label": defect,
            "probabilities": {choice: float(choice == defect) for choice in choices},
            "type": "choice",
        }
    }
    # The reference model expects JSON strings for structured fields and a
    # path object for each image, so do not flatten or rename these keys.
    return {
        "state": json.dumps(state),
        "images": [{"path": str(image)}],
        "questions": json.dumps(questions),
        "gold": json.dumps(gold),
    }


def load_defect_spectrum(split: str, revision: str = DATASET_REVISION) -> list[dict[str, Any]]:
    """Build adapter-compatible DS-MVTec rows for KFP training or evaluation.

    The split is generated per product with a deterministic 80/20 split. This
    preserves each product's defect choices instead of mixing unrelated product
    label sets into one decision question.
    """
    if split not in {"train", "test"}:
        raise ValueError("split must be train or test")
    # Pinning the revision makes pipeline runs reproducible and matches the PRD.
    downloaded_path = snapshot_download(
        repo_id=DATASET_ID,
        repo_type="dataset",
        revision=revision,
        allow_patterns="DS-MVTec/**",
    )
    root = Path(downloaded_path) / "DS-MVTec"
    rows: list[dict[str, Any]] = []
    for product_dir in sorted(path for path in root.iterdir() if path.is_dir()):
        image_root = product_dir / "image"
        defect_dirs = sorted(path for path in image_root.iterdir() if path.is_dir())
        choices = [path.name for path in defect_dirs]
        product_rows = [
            _row(product_dir.name, defect_dir.name, choices, image)
            for defect_dir in defect_dirs
            for image in sorted(defect_dir.iterdir())
        ]
        # Use a local RNG so loading data never changes process-global randomness.
        random.Random(42).shuffle(product_rows)
        split_at = max(int(len(product_rows) * 0.8), 2)
        rows.extend(product_rows[:split_at] if split == "train" else product_rows[split_at:])
    return rows


def split_training_rows(
    rows: list[dict[str, Any]], eval_fraction: float = 0.2, seed: int = 42
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split adapter training rows into train and validation subsets.

    The dataset adapter's ``test`` split remains untouched for independent
    final scoring. Grouping by product and gold label keeps every product's
    defect choices represented in both training and validation where enough
    examples exist.
    """
    if not 0 < eval_fraction < 1:
        raise ValueError("eval_fraction must be between 0 and 1")

    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in rows:
        state = json.loads(str(row["state"]))
        gold = json.loads(str(row["gold"]))
        key = (str(state["product_name"]), str(gold["defect"]["label"]))
        groups.setdefault(key, []).append(row)

    rng = random.Random(seed)
    train_rows: list[dict[str, Any]] = []
    eval_rows: list[dict[str, Any]] = []
    for key in sorted(groups):
        group = groups[key]
        rng.shuffle(group)
        if len(group) < 2:
            train_rows.extend(group)
            continue
        eval_count = max(1, min(len(group) - 1, round(len(group) * eval_fraction)))
        eval_rows.extend(group[:eval_count])
        train_rows.extend(group[eval_count:])
    return train_rows, eval_rows
