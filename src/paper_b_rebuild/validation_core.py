"""Cross-validation and prediction aggregation for axial-capacity models."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score
from sklearn.model_selection import GroupKFold, KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from paper_b_rebuild.paths import MAIN_AXIAL_CSV, PROCESSED, REPORTS, ROOT, TABLES, ensure_dirs

SEED = 20260429
N_SPLITS = 5
TARGET_P_UNSAFE = [0.10, 0.05, 0.01]

NUMERIC_FEATURES = [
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
]
CATEGORICAL_FEATURES = ["section_type"]


def make_one_hot() -> OneHotEncoder:
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:
        return OneHotEncoder(handle_unknown="ignore", sparse=False)


def make_preprocessor(scale_numeric: bool) -> ColumnTransformer:
    numeric_pipe = Pipeline([("scaler", StandardScaler())]) if scale_numeric else "passthrough"
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, NUMERIC_FEATURES),
            ("cat", make_one_hot(), CATEGORICAL_FEATURES),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def make_models() -> dict[str, Pipeline]:
    return {
        "ridge_log": Pipeline(
            [
                ("preprocess", make_preprocessor(scale_numeric=True)),
                ("model", Ridge(alpha=1.0)),
            ]
        ),
        "random_forest_log": Pipeline(
            [
                ("preprocess", make_preprocessor(scale_numeric=False)),
                (
                    "model",
                    RandomForestRegressor(
                        n_estimators=300,
                        min_samples_leaf=2,
                        max_features=0.85,
                        random_state=SEED,
                        n_jobs=-1,
                    ),
                ),
            ]
        ),
        "hist_gradient_boosting_log": Pipeline(
            [
                ("preprocess", make_preprocessor(scale_numeric=False)),
                (
                    "model",
                    HistGradientBoostingRegressor(
                        max_iter=300,
                        learning_rate=0.045,
                        l2_regularization=0.01,
                        min_samples_leaf=20,
                        random_state=SEED,
                    ),
                ),
            ]
        ),
    }


def iter_splits(df: pd.DataFrame, protocol: str):
    x = np.arange(len(df))
    if protocol == "random_kfold":
        splitter = KFold(n_splits=N_SPLITS, shuffle=True, random_state=SEED)
        yield from splitter.split(x)
    elif protocol == "reference_group_kfold":
        splitter = GroupKFold(n_splits=N_SPLITS)
        yield from splitter.split(x, groups=df["reference_group"])
    elif protocol == "leave_one_source_out":
        for source in sorted(df["source"].dropna().unique()):
            test_idx = np.where(df["source"].values == source)[0]
            train_idx = np.where(df["source"].values != source)[0]
            if len(train_idx) > 0 and len(test_idx) > 0:
                yield train_idx, test_idx
    else:
        raise ValueError(f"Unknown validation protocol: {protocol}")


def metric_row(frame: pd.DataFrame, model: str, protocol: str) -> dict[str, float | int | str]:
    ratio = frame["predicted_Pu_kN"] / frame["Pu_kN"]
    log_error = np.log(ratio)
    y_true_log = np.log(frame["Pu_kN"])
    y_pred_log = np.log(frame["predicted_Pu_kN"])
    return {
        "model": model,
        "protocol": protocol,
        "n_test": int(len(frame)),
        "n_folds": int(frame["fold"].nunique()),
        "r2_log": float(r2_score(y_true_log, y_pred_log)),
        "rmse_log": float(np.sqrt(np.mean((y_pred_log - y_true_log) ** 2))),
        "mae_log": float(np.mean(np.abs(y_pred_log - y_true_log))),
        "median_abs_ratio_error": float(np.median(np.abs(ratio - 1.0))),
        "mean_log_overprediction": float(np.mean(log_error)),
        "sigma_log_error": float(np.std(log_error, ddof=1)),
        "overprediction_probability": float(np.mean(log_error > 0.0)),
        "within_20pct": float(np.mean((ratio >= 0.8) & (ratio <= 1.2))),
        "p05_log_error": float(np.quantile(log_error, 0.05)),
        "p50_log_error": float(np.quantile(log_error, 0.50)),
        "p95_log_error": float(np.quantile(log_error, 0.95)),
    }


def uncertainty_rows(predictions: pd.DataFrame) -> list[dict[str, float | int | str]]:
    rows = []
    for (model, protocol), frame in predictions.groupby(["model", "protocol"], sort=True):
        log_error = np.log(frame["predicted_Pu_kN"] / frame["Pu_kN"])
        rows.append(
            {
                "model": model,
                "protocol": protocol,
                "n_test": int(len(frame)),
                "mean": float(np.mean(log_error)),
                "std": float(np.std(log_error, ddof=1)),
                "q01": float(np.quantile(log_error, 0.01)),
                "q05": float(np.quantile(log_error, 0.05)),
                "q50": float(np.quantile(log_error, 0.50)),
                "q95": float(np.quantile(log_error, 0.95)),
                "q99": float(np.quantile(log_error, 0.99)),
            }
        )
    return rows


def safety_factor_rows(predictions: pd.DataFrame) -> list[dict[str, float | int | str]]:
    rows = []
    for (model, protocol), frame in predictions.groupby(["model", "protocol"], sort=True):
        log_error = np.log(frame["predicted_Pu_kN"] / frame["Pu_kN"])
        for p_unsafe in TARGET_P_UNSAFE:
            required_gamma = float(np.exp(np.quantile(log_error, 1.0 - p_unsafe)))
            rows.append(
                {
                    "model": model,
                    "protocol": protocol,
                    "target_unsafe_probability": p_unsafe,
                    "required_prediction_reduction_factor": max(required_gamma, 1.0),
                    "empirical_exceedance_at_gamma_1_00": float(np.mean(log_error > np.log(1.00))),
                    "empirical_exceedance_at_gamma_1_10": float(np.mean(log_error > np.log(1.10))),
                    "empirical_exceedance_at_gamma_1_25": float(np.mean(log_error > np.log(1.25))),
                    "empirical_exceedance_at_gamma_1_50": float(np.mean(log_error > np.log(1.50))),
                }
            )
    return rows


def baseline_predictions(df: pd.DataFrame, protocol: str, fold: int, test_idx: np.ndarray) -> list[pd.DataFrame]:
    frame = df.iloc[test_idx].copy()
    outputs = []
    for model, col in {
        "additive_squash_baseline": "P_additive_squash_kN",
        "steel_plus_085_concrete_baseline": "P_steel_085conc_kN",
    }.items():
        out = frame.copy()
        out["model"] = model
        out["protocol"] = protocol
        out["fold"] = fold
        out["predicted_Pu_kN"] = out[col].clip(lower=1e-9)
        outputs.append(out)
    return outputs


def run_ml_predictions(df: pd.DataFrame, protocol: str, fold: int, train_idx: np.ndarray, test_idx: np.ndarray):
    models = make_models()
    x_train = df.iloc[train_idx][NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    x_test = df.iloc[test_idx][NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y_train = np.log(df.iloc[train_idx]["Pu_kN"].values)
    outputs = []
    for model_name, model in models.items():
        model.fit(x_train, y_train)
        pred = np.exp(model.predict(x_test))
        out = df.iloc[test_idx].copy()
        out["model"] = model_name
        out["protocol"] = protocol
        out["fold"] = fold
        out["predicted_Pu_kN"] = np.clip(pred, 1e-9, None)
        outputs.append(out)
    return outputs


def load_analysis_frame() -> tuple[pd.DataFrame, Path]:
    ensure_dirs()
    data_path = PROCESSED / MAIN_AXIAL_CSV
    df = pd.read_csv(data_path)
    df = df.dropna(subset=NUMERIC_FEATURES + CATEGORICAL_FEATURES + ["Pu_kN", "reference_group", "source"])
    df = df.reset_index(drop=True)
    return df, data_path


def build_predictions_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    prediction_frames: list[pd.DataFrame] = []
    protocols = ["random_kfold", "reference_group_kfold", "leave_one_source_out"]
    for protocol in protocols:
        for fold, (train_idx, test_idx) in enumerate(iter_splits(df, protocol), start=1):
            prediction_frames.extend(baseline_predictions(df, protocol, fold, test_idx))
            prediction_frames.extend(run_ml_predictions(df, protocol, fold, train_idx, test_idx))

    keep_columns = [
        "specimen_id",
        "source",
        "reference_group",
        "campaign_or_reference",
        "year",
        "section_type",
        "D_mm",
        "B_mm",
        "H_mm",
        "t_mm",
        "L_mm",
        "D_over_t",
        "L_over_D",
        "fy_MPa",
        "fc_MPa",
        "Pu_kN",
        "P_additive_squash_kN",
        "P_steel_085conc_kN",
        "model",
        "protocol",
        "fold",
        "predicted_Pu_kN",
    ]
    predictions = pd.concat(prediction_frames, ignore_index=True)
    predictions = predictions[keep_columns]
    predictions["prediction_ratio"] = predictions["predicted_Pu_kN"] / predictions["Pu_kN"]
    predictions["log_prediction_ratio"] = np.log(predictions["prediction_ratio"])
    return predictions


def run_validation_predictions_only() -> Path:
    df, data_path = load_analysis_frame()
    predictions = build_predictions_dataframe(df)
    predictions_path = TABLES / "validation_predictions_v1.csv"
    predictions.to_csv(predictions_path, index=False, encoding="utf-8-sig")

    summary = {
        "step": "predictions_only",
        "analysis_dataset": str(data_path.relative_to(ROOT)),
        "n_rows": int(len(df)),
        "n_reference_groups": int(df["reference_group"].nunique()),
        "prediction_rows": int(len(predictions)),
        "outputs": {"predictions": str(predictions_path.relative_to(ROOT))},
    }
    summary_path = REPORTS / "validation_predictions_v1_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return predictions_path


def run_validation_metrics_only() -> None:
    ensure_dirs()
    df, data_path = load_analysis_frame()
    predictions_path = TABLES / "validation_predictions_v1.csv"
    if not predictions_path.is_file():
        raise FileNotFoundError(f"Missing {predictions_path}; run scripts/04_run_models.py first.")

    predictions = pd.read_csv(predictions_path)
    metrics = pd.DataFrame(
        [
            metric_row(frame, model, protocol)
            for (model, protocol), frame in predictions.groupby(["model", "protocol"], sort=True)
        ]
    )
    metrics_path = TABLES / "validation_metrics_v1.csv"
    metrics.to_csv(metrics_path, index=False, encoding="utf-8-sig")

    uncertainty = pd.DataFrame(uncertainty_rows(predictions))
    uncertainty_path = TABLES / "residual_uncertainty_v1.csv"
    uncertainty.to_csv(uncertainty_path, index=False, encoding="utf-8-sig")

    safety = pd.DataFrame(safety_factor_rows(predictions))
    safety_path = TABLES / "screening_safety_factors_v1.csv"
    safety.to_csv(safety_path, index=False, encoding="utf-8-sig")

    best_focus = metrics[
        metrics["model"].isin(["hist_gradient_boosting_log", "random_forest_log", "ridge_log"])
    ].sort_values(["protocol", "rmse_log"])
    protocols = ["random_kfold", "reference_group_kfold", "leave_one_source_out"]
    summary = {
        "step": "metrics_from_predictions",
        "analysis_dataset": str(data_path.relative_to(ROOT)),
        "n_rows": int(len(df)),
        "n_reference_groups": int(df["reference_group"].nunique()),
        "protocols": protocols,
        "models": sorted(predictions["model"].unique().tolist()),
        "prediction_rows": int(len(predictions)),
        "best_ml_by_protocol": best_focus.groupby("protocol").head(1).to_dict(orient="records"),
        "outputs": {
            "predictions": str(predictions_path.relative_to(ROOT)),
            "metrics": str(metrics_path.relative_to(ROOT)),
            "uncertainty": str(uncertainty_path.relative_to(ROOT)),
            "safety": str(safety_path.relative_to(ROOT)),
        },
    }
    summary_path = REPORTS / "validation_analysis_v1_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
