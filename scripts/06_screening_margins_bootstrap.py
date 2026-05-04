from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_b_rebuild.paths import BOOTSTRAP, REPORTS, TABLES, ensure_dirs  # noqa: E402

SEED = 20260429
N_BOOT = 1000
TARGET_P_UNSAFE = [0.10, 0.05, 0.01]
FOCUS_MODELS = ["hist_gradient_boosting_log", "random_forest_log", "ridge_log"]


def bootstrap_gamma(errors: np.ndarray, target_p: float, rng: np.random.Generator) -> dict[str, float]:
    n = len(errors)
    q = 1.0 - target_p
    gammas = np.empty(N_BOOT)
    for i in range(N_BOOT):
        sample = rng.choice(errors, size=n, replace=True)
        gammas[i] = np.exp(np.quantile(sample, q))
    return {
        "bootstrap_mean_gamma": float(np.mean(gammas)),
        "bootstrap_ci05_gamma": float(np.quantile(gammas, 0.05)),
        "bootstrap_ci95_gamma": float(np.quantile(gammas, 0.95)),
    }


def write_histgb_replicate_file(pred: pd.DataFrame, rng: np.random.Generator) -> Path:
    hist = pred[pred["model"].eq("hist_gradient_boosting_log")].copy()
    rows: list[dict[str, object]] = []
    for (model, protocol), frame in hist.groupby(["model", "protocol"], sort=True):
        errors = frame["log_prediction_ratio"].to_numpy()
        for target_p in TARGET_P_UNSAFE:
            q = 1.0 - target_p
            for rep in range(N_BOOT):
                sample = rng.choice(errors, size=len(errors), replace=True)
                g = float(np.exp(np.quantile(sample, q)))
                rows.append(
                    {
                        "replicate": rep,
                        "model": model,
                        "protocol": protocol,
                        "target_unsafe_probability": target_p,
                        "gamma_bootstrap": max(g, 1.0),
                    }
                )
    out = pd.DataFrame(rows)
    path = BOOTSTRAP / "histgb_gamma_bootstrap_1000.csv"
    out.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def main() -> None:
    ensure_dirs()
    pred_all = pd.read_csv(TABLES / "validation_predictions_v1.csv")
    pred = pred_all[pred_all["model"].isin(FOCUS_MODELS)].copy()
    rows = []
    rng_summary = np.random.default_rng(SEED)
    for (model, protocol), frame in pred.groupby(["model", "protocol"], sort=True):
        errors = frame["log_prediction_ratio"].to_numpy()
        mu = float(np.mean(errors))
        sigma = float(np.std(errors, ddof=1))
        for target_p in TARGET_P_UNSAFE:
            empirical_gamma = float(np.exp(np.quantile(errors, 1.0 - target_p)))
            normal_gamma = float(np.exp(mu + norm.ppf(1.0 - target_p) * sigma))
            boot = bootstrap_gamma(errors, target_p, rng_summary)
            rows.append(
                {
                    "model": model,
                    "protocol": protocol,
                    "target_unsafe_probability": target_p,
                    "empirical_gamma": max(empirical_gamma, 1.0),
                    "normal_approx_gamma": max(normal_gamma, 1.0),
                    **{k: max(v, 1.0) for k, v in boot.items()},
                    "n": int(len(errors)),
                    "mean_log_error": mu,
                    "sigma_log_error": sigma,
                }
            )

    out_df = pd.DataFrame(rows)
    out_path = TABLES / "bootstrap_parametric_safety_factors_v1.csv"
    out_df.to_csv(out_path, index=False, encoding="utf-8-sig")

    rng_repl = np.random.default_rng(SEED + 1)
    histgb_path = write_histgb_replicate_file(pred_all, rng_repl)

    summ_hist = out_df[out_df["model"].eq("hist_gradient_boosting_log")]
    summ_path = BOOTSTRAP / "bootstrap_summary.csv"
    summ_hist.to_csv(summ_path, index=False, encoding="utf-8-sig")

    summary = {
        "bootstrap_replicates": N_BOOT,
        "focus_models": FOCUS_MODELS,
        "output_tables": str(out_path.relative_to(ROOT)),
        "output_histgb_replicates": str(histgb_path.relative_to(ROOT)),
        "bootstrap_summary_histgb": str(summ_path.relative_to(ROOT)),
        "hist_gradient_boosting_rows": summ_hist.to_dict(orient="records"),
    }
    summary_path = REPORTS / "bootstrap_uncertainty_v1_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
