from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
MAIN = PROC / "cfst_axial_main_2715.csv"


def test_main_dataset_rowcount():
    df = pd.read_csv(MAIN)
    assert len(df) == 2715


def test_reference_group_count():
    df = pd.read_csv(MAIN)
    assert df["reference_group"].nunique() == 166


def test_model_inputs_exclude_labels():
    allowed = {
        "D_mm",
        "t_mm",
        "L_mm",
        "D_over_t",
        "L_over_D",
        "fy_MPa",
        "fc_MPa",
        "steel_area_mm2",
        "concrete_area_mm2",
        "steel_ratio",
        "P_additive_squash_kN",
        "P_steel_085conc_kN",
        "section_type",
    }
    assert allowed.issubset(set(pd.read_csv(MAIN).columns))
    forbidden = {"reference_group", "source", "reference_normalized"}
    assert not (forbidden & allowed)


def test_group_kfold_no_leakage():
    splits = pd.read_csv(ROOT / "data" / "splits" / "reference_group_kfold_splits.csv")
    test = splits[splits["split"] == "test"]
    main = pd.read_csv(MAIN)[["specimen_id", "reference_group"]]
    merged = test.merge(main, on="specimen_id", how="left")
    for _, frame in merged.groupby("reference_group"):
        folds = frame["fold"].unique()
        assert len(folds) == 1, "reference group appears in multiple test folds"


def test_loso_two_directions():
    splits = pd.read_csv(ROOT / "data" / "splits" / "leave_one_source_out_splits.csv")
    assert splits["fold"].nunique() == 2


def test_histgb_key_metrics():
    m = pd.read_csv(ROOT / "results" / "tables" / "validation_metrics_v1.csv")
    h = m[m["model"].eq("hist_gradient_boosting_log")].set_index("protocol")
    assert abs(h.loc["random_kfold", "rmse_log"] - 0.105_251_898_110_817) < 1e-3
    assert abs(h.loc["reference_group_kfold", "rmse_log"] - 0.195_505_090_212_912) < 1e-3
    assert abs(h.loc["leave_one_source_out", "rmse_log"] - 0.193_424_786_422_303) < 1e-3


def test_histgb_sigma_inflation():
    m = pd.read_csv(ROOT / "results" / "tables" / "validation_metrics_v1.csv")
    h = m[m["model"].eq("hist_gradient_boosting_log")].set_index("protocol")
    base = h.loc["random_kfold", "sigma_log_error"]
    for proto in ["reference_group_kfold", "leave_one_source_out"]:
        ratio = h.loc[proto, "sigma_log_error"] / base
        assert 1.83 < ratio < 1.87


def test_histgb_screening_gamma05():
    s = pd.read_csv(ROOT / "results" / "tables" / "screening_safety_factors_v1.csv")
    h = s[
        (s["model"].eq("hist_gradient_boosting_log")) & (s["target_unsafe_probability"].eq(0.05))
    ].set_index("protocol")
    assert abs(h.loc["random_kfold", "required_prediction_reduction_factor"] - 1.1718275688515576) < 1e-3
    assert abs(h.loc["reference_group_kfold", "required_prediction_reduction_factor"] - 1.318355055461846) < 1e-3
    assert abs(h.loc["leave_one_source_out", "required_prediction_reduction_factor"] - 1.3179529233534635) < 1e-3
