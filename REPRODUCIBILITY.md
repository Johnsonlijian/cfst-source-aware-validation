# Reproducibility checklist

## Environment

```bash
conda env create -f environment.yml
conda activate cfst-source-aware-validation
python scripts/00_check_environment.py
```

Alternative:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/00_check_environment.py
```

## End-to-end recomputation

From the repository root:

```bash
python scripts/03_make_validation_splits.py
python scripts/04_run_models.py
python scripts/05_compute_residual_metrics.py
python scripts/06_screening_margins_bootstrap.py
python scripts/07_make_tables.py
python scripts/08_make_figures.py
```

Use a non-interactive matplotlib backend if you run headless (PowerShell example):

```powershell
$env:MPLBACKEND="Agg"
python scripts/08_make_figures.py
```

## Quality gates

```bash
python scripts/check_public_release.py
python -m pytest tests/ -q
```

## Tables

`scripts/07_make_tables.py` rewrites:

- `results/tables/Table1_dataset_summary_v1.csv` and alias `table1_dataset_breakdown.csv`
- `results/tables/Table2_validation_metrics_v1.csv` and alias `table2_validation_metrics.csv`
- `results/tables/Table3_screening_safety_factors_v1.csv` and alias `table3_screening_margins.csv`

## Figures

`scripts/08_make_figures.py` writes six figure stems under `results/figures/`:

- `fig1_data_workflow`
- `fig2_pca_source_domain`
- `fig3_validation_matrix`
- `fig4_histgb_residual_distributions`
- `fig5_screening_exceedance_curve`
- `fig6_sigma_inflation`

## Expected key numbers (HistGB focus)

Dataset:

- Main axial specimens: **n = 2,715**
- Reference groups: **166**
- Section counts in freeze summary: **1,515 circular**, **1,200 rectangular**

HistGB `rmse_log`:

- Random K-fold ≈ **0.105**
- Reference-group K-fold ≈ **0.196**
- Leave-one-source-out ≈ **0.193**

HistGB residual standard deviation (log prediction ratio) inflation vs random K-fold is ≈ **1.84–1.86**
for both source-aware protocols.

HistGB empirical prediction-reduction factor at **5%** unsafe probability target:

- Random K-fold ≈ **1.172**
- Reference-group K-fold ≈ **1.318**
- LOSO ≈ **1.318**

Residual quantiles (log prediction ratio) for HistGB (`results/tables/residual_uncertainty_v1.csv`):

- `q95` ≈ **0.159 / 0.276 / 0.276** for random / reference-group / LOSO respectively (rounded here for readability).

## Troubleshooting

- If `04_run_models.py` is slow: reduce `n_jobs` in `RandomForestRegressor` inside
  `src/paper_b_rebuild/validation_core.py` (trades speed for wall time).
- If figures are blank: ensure `MPLBACKEND=Agg` on servers without GUI support.
- If bootstrap draws differ slightly in the mean gamma summaries, confirm you are on `scikit-learn`
  versions consistent with `requirements.txt` / `environment.yml` and the fixed seeds documented in
  `validation_core.py`.
