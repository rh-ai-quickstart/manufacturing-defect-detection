import json

from defect_training.dataset import split_training_rows


def _row(index: int) -> dict[str, str]:
    return {
        "state": json.dumps({"product_name": "bottle"}),
        "gold": json.dumps({"defect": {"label": "scratch"}}),
        "images": json.dumps([{"path": f"{index}.png"}]),
    }


def test_split_training_rows_keeps_validation_out_of_training() -> None:
    train_rows, eval_rows = split_training_rows([_row(index) for index in range(10)])

    assert len(train_rows) == 8
    assert len(eval_rows) == 2
    assert {row["images"] for row in train_rows}.isdisjoint({row["images"] for row in eval_rows})
