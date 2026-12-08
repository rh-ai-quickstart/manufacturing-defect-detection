import json
import random
from pathlib import Path
from typing import Any

from huggingface_hub import snapshot_download  # pyright: ignore[reportUnknownVariableType]

DATASET_ID = "DefectSpectrum/Defect_Spectrum"
DATASET_REVISION = "a00e814d12595f394a819f34132f058457099f07"


def _row(product: str, defect: str, choices: list[str], image: Path) -> dict[str, str | list[dict[str, str]]]:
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
    return {
        "state": json.dumps(state),
        "images": [{"path": str(image)}],
        "questions": json.dumps(questions),
        "gold": json.dumps(gold),
    }


def load_defect_spectrum(split: str, revision: str = DATASET_REVISION) -> list[dict[str, Any]]:
    """Build the adapter-compatible DS-MVTec rows for KFP training or evaluation."""
    if split not in {"train", "test"}:
        raise ValueError("split must be train or test")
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
        random.Random(42).shuffle(product_rows)
        split_at = max(int(len(product_rows) * 0.8), 2)
        rows.extend(product_rows[:split_at] if split == "train" else product_rows[split_at:])
    return rows
