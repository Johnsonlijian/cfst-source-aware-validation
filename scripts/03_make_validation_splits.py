from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_b_rebuild.paths import SPLITS, ensure_dirs  # noqa: E402
from paper_b_rebuild.validation_core import iter_splits, load_analysis_frame  # noqa: E402


def export_splits(df: pd.DataFrame, protocol: str, path: Path) -> None:
    rows = []
    for fold, (train_idx, test_idx) in enumerate(iter_splits(df, protocol), start=1):
        rows.extend([{"protocol": protocol, "fold": fold, "row_index": int(i), "split": "train"} for i in train_idx])
        rows.extend([{"protocol": protocol, "fold": fold, "row_index": int(i), "split": "test"} for i in test_idx])
    out = pd.DataFrame(rows)
    out["specimen_id"] = out["row_index"].map(df["specimen_id"].to_dict())
    out.to_csv(path, index=False, encoding="utf-8-sig")


def main() -> None:
    ensure_dirs()
    df, _ = load_analysis_frame()
    export_splits(df, "random_kfold", SPLITS / "random_kfold_splits.csv")
    export_splits(df, "reference_group_kfold", SPLITS / "reference_group_kfold_splits.csv")
    export_splits(df, "leave_one_source_out", SPLITS / "leave_one_source_out_splits.csv")
    print(f"Wrote split files under {SPLITS}")


if __name__ == "__main__":
    main()
