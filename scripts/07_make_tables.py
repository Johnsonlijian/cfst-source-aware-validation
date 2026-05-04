from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_b_rebuild.paths import PROCESSED, REPORTS, TABLES, ensure_dirs  # noqa: E402
from paper_b_rebuild.validation_core import MAIN_AXIAL_CSV  # noqa: E402

MODEL_LABELS = {
    "additive_squash_baseline": "Additive baseline",
    "steel_plus_085_concrete_baseline": "Steel+0.85 concrete",
    "ridge_log": "Ridge",
    "random_forest_log": "Random forest",
    "hist_gradient_boosting_log": "HistGB",
}

PROTOCOL_LABELS = {
    "random_kfold": "Random K-fold",
    "reference_group_kfold": "Reference-group K-fold",
    "leave_one_source_out": "Leave-one-source-out",
}


def write_manuscript_tables(df: pd.DataFrame, metrics: pd.DataFrame, safety: pd.DataFrame) -> list[str]:
    table_paths: list[str] = []
    table1 = (
        df.groupby(["source", "section_type"], dropna=False)
        .agg(
            n=("specimen_id", "count"),
            references=("reference_group", "nunique"),
            D_median=("D_mm", "median"),
            fy_median=("fy_MPa", "median"),
            fc_median=("fc_MPa", "median"),
            Pu_median=("Pu_kN", "median"),
        )
        .reset_index()
    )
    path1 = TABLES / "Table1_dataset_summary_v1.csv"
    table1.to_csv(path1, index=False, encoding="utf-8-sig")
    table_paths.append(str(path1.relative_to(ROOT)))

    table2 = metrics[
        metrics["model"].isin(
            ["additive_squash_baseline", "ridge_log", "random_forest_log", "hist_gradient_boosting_log"]
        )
    ].copy()
    table2["model"] = table2["model"].map(MODEL_LABELS)
    table2["protocol"] = table2["protocol"].map(PROTOCOL_LABELS)
    table2 = table2[
        [
            "model",
            "protocol",
            "r2_log",
            "rmse_log",
            "mae_log",
            "sigma_log_error",
            "within_20pct",
            "overprediction_probability",
        ]
    ]
    path2 = TABLES / "Table2_validation_metrics_v1.csv"
    table2.to_csv(path2, index=False, encoding="utf-8-sig")
    table_paths.append(str(path2.relative_to(ROOT)))

    table3 = safety[
        safety["model"].eq("hist_gradient_boosting_log")
        & safety["target_unsafe_probability"].isin([0.10, 0.05, 0.01])
    ].copy()
    table3["protocol"] = table3["protocol"].map(PROTOCOL_LABELS)
    table3 = table3[
        [
            "protocol",
            "target_unsafe_probability",
            "required_prediction_reduction_factor",
            "empirical_exceedance_at_gamma_1_00",
            "empirical_exceedance_at_gamma_1_10",
            "empirical_exceedance_at_gamma_1_25",
            "empirical_exceedance_at_gamma_1_50",
        ]
    ]
    path3 = TABLES / "Table3_screening_safety_factors_v1.csv"
    table3.to_csv(path3, index=False, encoding="utf-8-sig")
    table_paths.append(str(path3.relative_to(ROOT)))

    shutil.copy2(path1, TABLES / "table1_dataset_breakdown.csv")
    shutil.copy2(path2, TABLES / "table2_validation_metrics.csv")
    shutil.copy2(path3, TABLES / "table3_screening_margins.csv")
    return table_paths


def main() -> None:
    ensure_dirs()
    df = pd.read_csv(PROCESSED / MAIN_AXIAL_CSV)
    metrics = pd.read_csv(TABLES / "validation_metrics_v1.csv")
    safety = pd.read_csv(TABLES / "screening_safety_factors_v1.csv")
    tables = write_manuscript_tables(df, metrics, safety)
    summary = {"tables": tables}
    out = REPORTS / "tables_v1_summary.json"
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
