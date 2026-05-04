from __future__ import annotations

import json
import sys
from pathlib import Path
from textwrap import fill

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_b_rebuild.paths import FIGURES, PROCESSED, REPORTS, TABLES, ensure_dirs  # noqa: E402
from paper_b_rebuild.validation_core import MAIN_AXIAL_CSV  # noqa: E402

PALETTE = {
    "random_kfold": "#2B6CB0",
    "reference_group_kfold": "#D1495B",
    "leave_one_source_out": "#2A9D8F",
}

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


def set_style() -> None:
    sns.set_theme(style="whitegrid", context="paper", font_scale=1.15)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.dpi": 140,
            "savefig.dpi": 400,
        }
    )


def save_public(fig: plt.Figure, base: str) -> list[str]:
    png = FIGURES / f"{base}.png"
    pdf = FIGURES / f"{base}.pdf"
    fig.savefig(png, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    return [str(png.relative_to(ROOT)), str(pdf.relative_to(ROOT))]


def figure_1_lineage(freeze_summary: dict) -> list[str]:
    labels = [
        ("Interim parsed records", freeze_summary["rows_interim_basic_filtered"]),
        ("Geometry / quality retained", freeze_summary["rows_after_geometry_and_quality_filters"]),
        ("Exact duplicates removed", freeze_summary["rows_removed_as_exact_duplicates"]),
        ("All-compression clean dataset", freeze_summary["rows_clean_v1_all_compression"]),
        ("Main axial dataset (this study)", freeze_summary["rows_clean_v1_axial_main"]),
    ]
    fig, ax = plt.subplots(figsize=(5.9, 7.35))
    ax.set_axis_off()
    fig.subplots_adjust(left=0.06, right=0.94, top=0.90, bottom=0.14)

    ax.text(
        0.5,
        0.97,
        "Data reconstruction and freezing workflow",
        ha="center",
        va="top",
        fontsize=11.5,
        fontweight="bold",
        color="#0f172a",
        transform=fig.transFigure,
    )

    n = len(labels)
    y_centers = np.linspace(0.82, 0.18, n)
    x_c = 0.5
    for i, ((label, count), y) in enumerate(zip(labels, y_centers)):
        color = "#FDE8E8" if i == 2 else "#E8F1FA"
        count_txt = f"{count:,}"
        if i == 2:
            count_txt = f"−{count:,} (records)"
        body = f"{label}\n{count_txt}"
        ax.text(
            x_c,
            y,
            body,
            ha="center",
            va="center",
            fontsize=10,
            linespacing=1.25,
            bbox=dict(boxstyle="round,pad=0.5", facecolor=color, edgecolor="#334155", linewidth=1.05),
            transform=ax.transAxes,
        )
        if i < n - 1:
            y0 = y - 0.062
            y1 = y_centers[i + 1] + 0.062
            ax.annotate(
                "",
                xy=(x_c, y1),
                xytext=(x_c, y0),
                xycoords=ax.transAxes,
                textcoords=ax.transAxes,
                arrowprops=dict(arrowstyle="-|>", lw=1.35, color="#334155", mutation_scale=12),
            )

    note = fill(
        "Note: Dryad metadata was archived in v1, but the XLS workbook was not included because "
        "automated access returned validation/authorization pages rather than the raw spreadsheet.",
        width=92,
    )
    fig.text(
        0.5,
        0.045,
        note,
        ha="center",
        va="bottom",
        fontsize=8.6,
        color="#475569",
        linespacing=1.35,
    )

    return save_public(fig, "fig1_data_workflow")


def figure_2_pca(df: pd.DataFrame) -> list[str]:
    features = [
        "D_mm",
        "t_mm",
        "L_mm",
        "D_over_t",
        "L_over_D",
        "fy_MPa",
        "fc_MPa",
        "steel_ratio",
        "P_additive_squash_kN",
    ]
    work = df.dropna(subset=features + ["source", "section_type"]).copy()
    x = np.log1p(work[features].clip(lower=0.0))
    pcs = PCA(n_components=2, random_state=20260429).fit_transform(StandardScaler().fit_transform(x))
    work["PC1"] = pcs[:, 0]
    work["PC2"] = pcs[:, 1]
    source_labels = {
        "mendeley_thai_2021": "Mendeley",
        "denavit_composite_column_database": "Denavit",
    }
    work["source_label"] = work["source"].map(source_labels).fillna(work["source"])
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    sns.scatterplot(
        data=work,
        x="PC1",
        y="PC2",
        hue="source_label",
        style="section_type",
        s=22,
        alpha=0.72,
        linewidth=0,
        ax=ax,
        palette=["#2B6CB0", "#D1495B"],
    )
    ax.set_xlabel("PC1 of log-scaled geometry/material features")
    ax.set_ylabel("PC2 of log-scaled geometry/material features")
    ax.legend(frameon=False, loc="best", fontsize=8)
    return save_public(fig, "fig2_pca_source_domain")


def figure_3_matrix(metrics: pd.DataFrame) -> list[str]:
    work = metrics.copy()
    work["model_label"] = work["model"].map(MODEL_LABELS)
    work["protocol_label"] = work["protocol"].map(PROTOCOL_LABELS)
    order_models = ["Additive baseline", "Steel+0.85 concrete", "Ridge", "Random forest", "HistGB"]
    order_protocols = ["Random K-fold", "Reference-group K-fold", "Leave-one-source-out"]
    pivot = work.pivot(index="model_label", columns="protocol_label", values="rmse_log")
    pivot = pivot.loc[order_models, order_protocols]
    fig, ax = plt.subplots(figsize=(7.4, 4.9))
    sns.heatmap(
        pivot,
        annot=True,
        fmt=".3f",
        cmap="YlGnBu_r",
        linewidths=0.5,
        linecolor="white",
        cbar_kws={"label": "RMSE of log prediction ratio"},
        ax=ax,
    )
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.tick_params(axis="x", rotation=25)
    ax.tick_params(axis="y", rotation=0)
    return save_public(fig, "fig3_validation_matrix")


def figure_4_residuals(pred: pd.DataFrame) -> list[str]:
    work = pred[pred["model"].eq("hist_gradient_boosting_log")].copy()
    work["protocol_label"] = work["protocol"].map(PROTOCOL_LABELS)
    order = ["Random K-fold", "Reference-group K-fold", "Leave-one-source-out"]
    fig, ax = plt.subplots(figsize=(7.4, 4.9))
    sns.violinplot(
        data=work,
        x="protocol_label",
        y="log_prediction_ratio",
        hue="protocol_label",
        order=order,
        hue_order=order,
        inner="quartile",
        cut=0,
        linewidth=0.9,
        palette=[PALETTE[p] for p in ["random_kfold", "reference_group_kfold", "leave_one_source_out"]],
        ax=ax,
        legend=False,
    )
    ax.axhline(0, color="#334155", lw=1.0, ls="--")
    ax.set_xlabel("")
    ax.set_ylabel("log(predicted / measured capacity)")
    ax.tick_params(axis="x", rotation=18)
    return save_public(fig, "fig4_histgb_residual_distributions")


def figure_5_safety_curves(pred: pd.DataFrame) -> list[str]:
    work = pred[pred["model"].eq("hist_gradient_boosting_log")].copy()
    gammas = np.linspace(0.90, 1.80, 91)
    rows = []
    for protocol, frame in work.groupby("protocol"):
        errors = frame["log_prediction_ratio"].to_numpy()
        for gamma in gammas:
            rows.append(
                {
                    "protocol": protocol,
                    "gamma": gamma,
                    "exceedance_probability": float(np.mean(errors > np.log(gamma))),
                }
            )
    curve = pd.DataFrame(rows)
    fig, ax = plt.subplots(figsize=(7.2, 4.9))
    for protocol, frame in curve.groupby("protocol"):
        ax.plot(
            frame["gamma"],
            frame["exceedance_probability"],
            label=PROTOCOL_LABELS[protocol],
            lw=2.0,
            color=PALETTE[protocol],
        )
    for target in [0.10, 0.05, 0.01]:
        ax.axhline(target, color="#94A3B8", lw=0.8, ls=":")
        ax.text(1.805, target, f"{target:.0%}", va="center", fontsize=8, color="#475569")
    ax.set_xlim(0.9, 1.82)
    ax.set_ylim(0, 0.55)
    ax.set_xlabel("Prediction reduction factor, gamma")
    ax.set_ylabel("Empirical probability that prediction/gamma exceeds test capacity")
    ax.legend(frameon=False, fontsize=8)
    return save_public(fig, "fig5_screening_exceedance_curve")


def figure_6_robustness(metrics: pd.DataFrame) -> list[str]:
    ml = metrics[metrics["model"].isin(["ridge_log", "random_forest_log", "hist_gradient_boosting_log"])].copy()
    base = ml[ml["protocol"].eq("random_kfold")][["model", "sigma_log_error", "rmse_log"]]
    base = base.rename(columns={"sigma_log_error": "sigma_random", "rmse_log": "rmse_random"})
    work = ml.merge(base, on="model", how="left")
    work = work[~work["protocol"].eq("random_kfold")].copy()
    work["sigma_inflation_vs_random"] = work["sigma_log_error"] / work["sigma_random"]
    work["model_label"] = work["model"].map(MODEL_LABELS)
    work["protocol_label"] = work["protocol"].map(PROTOCOL_LABELS)
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    sns.barplot(
        data=work,
        x="model_label",
        y="sigma_inflation_vs_random",
        hue="protocol_label",
        palette=[PALETTE["leave_one_source_out"], PALETTE["reference_group_kfold"]],
        ax=ax,
    )
    ax.axhline(1.0, color="#334155", lw=1.0, ls="--")
    ax.set_xlabel("")
    ax.set_ylabel("Residual-standard-deviation inflation vs random K-fold")
    ax.legend(frameon=False, fontsize=8, title="")
    return save_public(fig, "fig6_sigma_inflation")


def main() -> None:
    ensure_dirs()
    set_style()
    df = pd.read_csv(PROCESSED / MAIN_AXIAL_CSV)
    metrics = pd.read_csv(TABLES / "validation_metrics_v1.csv")
    pred = pd.read_csv(TABLES / "validation_predictions_v1.csv")
    freeze_summary = json.loads((REPORTS / "freeze_v1_summary.json").read_text(encoding="utf-8"))

    produced: list[str] = []
    produced.extend(figure_1_lineage(freeze_summary))
    produced.extend(figure_2_pca(df))
    produced.extend(figure_3_matrix(metrics))
    produced.extend(figure_4_residuals(pred))
    produced.extend(figure_5_safety_curves(pred))
    produced.extend(figure_6_robustness(metrics))

    summary = {"figures": produced, "focus_model_for_uncertainty_figures": "hist_gradient_boosting_log"}
    out = REPORTS / "figures_v1_summary.json"
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
