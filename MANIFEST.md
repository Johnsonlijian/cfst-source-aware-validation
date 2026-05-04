# Manifest of public artifacts

## Top-level

- `README.md` — overview, reproduction quick start, citation, licenses.
- `LICENSE` — MIT (code and scripts).
- `LICENSE-DATA` — CC BY 4.0 (processed data, tables, figures, bootstrap exports where applicable).
- `CITATION.cff` — software citation metadata (add Zenodo DOI after archival).
- `.zenodo.json` — Zenodo metadata (GitHub URL: `Johnsonlijian/cfst-source-aware-validation`).
- `MANIFEST.md` — this file.
- `DATA_AVAILABILITY.md` — redistribution boundary and provenance.
- `REPRODUCIBILITY.md` — exact commands and expected benchmark numbers.
- `ZENODO_RELEASE_STEPS.md` — manual Zenodo + GitHub release checklist.
- `PAPER_DATA_AVAILABILITY.md` — paste-ready manuscript wording (no publisher-specific venue names).
- `requirements.txt` / `environment.yml` — Python dependencies.

## Data

- `data/processed/cfst_axial_main_2715.csv` — frozen main axial dataset (2,715 rows).
- `data/processed/cfst_all_compression_sensitivity_3360.csv` — sensitivity all-compression dataset.
- `data/processed/source_reference_groups.csv` — reference-group coverage by source.
- `data/processed/duplicate_keys_removed.csv` — removed duplicate keys in v1 freeze.
- `data/processed/data_dictionary.csv` — column list + notes.
- `data/processed/cfst_capacity_schema_v1.json` — schema notes.
- `data/splits/*.csv` — row-index split definitions for random K-fold, reference-group K-fold, LOSO.
- `data/raw_inventory/raw_sources_inventory.csv` — file inventory from rebuild (paths relative to internal tree).
- `data/raw_inventory/checksums_or_source_links.md` — bibliographic pointers (not a full citation manager export).

## Results (generated + archived)

- `results/tables/validation_predictions_v1.csv` — long-form predictions for all models and protocols.
- `results/tables/validation_metrics_v1.csv` — RMSE/MAE/σ summaries used for paper tables.
- `results/tables/residual_uncertainty_v1.csv` — residual quantiles by model/protocol.
- `results/tables/supplementary_residual_quantiles.csv` — alias of residual uncertainty for readers.
- `results/tables/screening_safety_factors_v1.csv` — empirical prediction-reduction factors by unsafe target.
- `results/tables/bootstrap_parametric_safety_factors_v1.csv` — bootstrap summaries for focus ML models.
- `results/tables/Table*_*.csv` — manuscript-ready tables (v1 naming) + `table*_*.csv` aliases.
- `results/bootstrap/histgb_gamma_bootstrap_1000.csv` — replicate-level HistGB bootstrap draws.
- `results/bootstrap/bootstrap_summary.csv` — HistGB-focused bootstrap summary export.
- `results/figures/fig*.png` / `fig*.pdf` — six main figures.
- `results/reports/*.json` — machine-readable summaries (freeze, validation, bootstrap, figures).

## Source code

- `src/paper_b_rebuild/` — small path/config + validation implementation.
- `scripts/00_check_environment.py` — environment probe.
- `scripts/01_build_processed_dataset.py` / `02_deduplicate_sources.py` — pointers for full rebuild (optional).
- `scripts/03_make_validation_splits.py` — export split CSVs.
- `scripts/04_run_models.py` — CV training + prediction export.
- `scripts/05_compute_residual_metrics.py` — metrics / uncertainty / screening from predictions.
- `scripts/06_screening_margins_bootstrap.py` — bootstrap uncertainty for empirical margins.
- `scripts/07_make_tables.py` — manuscript table CSV generation.
- `scripts/08_make_figures.py` — figure export (PNG+PDF).
- `scripts/check_public_release.py` — best-effort sensitive-string scan.

## Tests

- `tests/*.py` — schema, leakage guards, key numeric benchmarks.

## Manuscript folder

- `manuscript/README.md` — optional place to drop a camera-ready PDF; not required for reproducibility.
