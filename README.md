# Source-aware validation of axial-capacity models for concrete-filled steel tubular columns

**Public repository:** https://github.com/Johnsonlijian/cfst-source-aware-validation  
**Short description:** Reproducible source-aware validation benchmark for machine-learning axial-capacity models of concrete-filled steel tubular columns.

## Version and publication

This repository contains the **May 2026 baseline** archived as
[Zenodo v1.0.0 (10.5281/zenodo.20019126)](https://doi.org/10.5281/zenodo.20019126).
For the peer-reviewed analysis and final results, see the
[published article (10.1007/s13296-026-01112-4)](https://doi.org/10.1007/s13296-026-01112-4)
and Springer's [Online Resource 2 workbook](https://static-content.springer.com/esm/art%3A10.1007%2Fs13296-026-01112-4/MediaObjects/13296_2026_1112_MOESM2_ESM.xlsx).
The stored May baseline HistGB 5% screening factor for LOSO is **1.318**.
The article reports **1.331** for its standard LOSO analysis.

The originally posted workbook's S02 worksheet contained earlier reference-group K-fold
assignments. This CSV gives the train and test membership for all five folds used in the
published reference-group analysis. The zero-based `row_index` follows the row order in
`data/processed/cfst_axial_main_2715.csv`.
[Download the published S02 fold assignments (CSV)](https://raw.githubusercontent.com/Johnsonlijian/cfst-source-aware-validation/main/data/splits/S02_group_kfold_published.csv).

In the standard LOSO analysis, each fold holds out one entire parent database and
retains the 28 reference groups shared by the two databases.

## Baseline benchmark

The May snapshot contains a frozen benchmark for comparing **random K-fold**,
**reference-group K-fold**, and **leave-one-source-out (LOSO)** validation when calibrating and
auditing machine-learning models for **concentric axial capacity** of **concrete-filled steel tubular
(CFST)** columns. The package contains harmonized labels, deterministic split tables, validation
outputs, screening-margin bootstrap summaries, and figure/table generators. Mechanics baselines are
**transparent numerical anchors** (additive squash and steel + 0.85·fc composites), not calibrated
AISC/EC4/GB design equations. Screening factors are **empirical component-level margins** derived from
pooled residuals, not codified resistance factors.

## Repository contents

- **`data/processed/`** — frozen CSVs (n = **2,715** axial specimens; **166** reference groups;
  **1,515** circular / **1,200** rectangular columns in the main subset).
- **`data/splits/`** — exported CV folds (random / grouped / LOSO) with stable `row_index` keys.
- **`results/tables/`** — predictions, metrics, residual quantiles, screening tables, manuscript table exports.
- **`results/bootstrap/`** — HistGB bootstrap draws at key unsafe-probability targets.
- **`results/figures/`** — six figures (PNG + PDF).
- **`src/paper_b_rebuild/`** — paths + validation core (`validation_core.py`).
- **`scripts/`** — numbered pipeline (`00`–`08`) plus `check_public_release.py`.
- **`tests/`** — `pytest` checks for schema, leakage guards, and headline benchmark numbers.

See `MANIFEST.md` for a file-by-file map and `DATA_AVAILABILITY.md` for redistribution boundaries.

## Data provenance

The frozen CSVs reconstruct public-source CFST benchmark rows (Mendeley / Thai-type dataset +
Denavit composite column database) under a documented harmonization and duplicate-removal workflow.
Raw vendor spreadsheets may carry **redistribution limits**; therefore they are listed in
`data/raw_inventory/` but **not** shipped here. Always cite the upstream repositories you used when
reconstructing the database (commonly associated with **Thai et al. 2019** and **Denavit and Hajjar
2014** in related bibliographies — verify final references in your manuscript).

## Minimal environment setup

```bash
conda env create -f environment.yml
conda activate cfst-source-aware-validation
python scripts/00_check_environment.py
```

or `pip install -r requirements.txt` inside a virtual environment.

## Run the May baseline workflow

```bash
python scripts/03_make_validation_splits.py
python scripts/04_run_models.py
python scripts/05_compute_residual_metrics.py
python scripts/06_screening_margins_bootstrap.py
python scripts/07_make_tables.py
python scripts/08_make_figures.py
python -m pytest tests/ -q
python scripts/check_public_release.py
```

Headless matplotlib tip (Windows PowerShell):  
`$env:MPLBACKEND="Agg"; python scripts/08_make_figures.py`

Full detail: `REPRODUCIBILITY.md`.

## Stored May baseline results (HistGB)

- **RMSE (log space)** ≈ **0.105 / 0.196 / 0.193** for random K-fold / reference-group K-fold / LOSO.
- **Residual σ inflation** vs random K-fold ≈ **1.84–1.86** for both source-aware protocols.
- **Empirical 5% screening factor** ≈ **1.17** (random) vs ≈ **1.32** (both source-aware protocols at the reported precision).

Exact CSV fields live in `results/tables/validation_metrics_v1.csv` and
`results/tables/screening_safety_factors_v1.csv`.

## Citation

Cite [Zenodo v1.0.0](https://doi.org/10.5281/zenodo.20019126) when using the May benchmark.
Cite the [published article](https://doi.org/10.1007/s13296-026-01112-4) when referring to the
peer-reviewed analyses and final results. Cite the primary databases when reconstructing
rows from raw sources.

## License

Code is released under the **MIT License** (`LICENSE`).  
Processed data, tables, and figures are released under **CC BY 4.0** (`LICENSE-DATA`) unless marked
otherwise. Raw third-party source data are **not redistributed** unless their licenses permit doing so.

## Contact

**Lijian Ren** — School of Civil Engineering, Inner Mongolia University of Technology.  
**ORCID:** https://orcid.org/0000-0003-1629-4368
