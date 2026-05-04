# Data availability and redistribution policy

The repository provides the **frozen processed dataset** used for the reported validation analyses.
**Raw third-party source files are not redistributed** unless redistribution is permitted by their
original licenses and you explicitly choose to add them in a private working copy. Instead, **source
inventories**, **processing scripts**, and **data dictionaries** are provided to document the
reconstruction and harmonization workflow.

## What is public here

- Processed CSVs under `data/processed/` (including harmonized labels and duplicate keys documentation).
- Deterministic CV split tables under `data/splits/`.
- Validation outputs under `results/tables/` and bootstrap exports under `results/bootstrap/`.
- Figure exports under `results/figures/` (PNG + PDF).
- Executable analysis code under `src/` and `scripts/`.

## What is intentionally not shipped by default

- Third-party raw workbooks (for example, vendor XLS/XLSX downloads) and expanded raw trees that may
  carry redistribution constraints.
- Private absolute paths, credentials, tokens, cookies, or other secrets (see `scripts/check_public_release.py`).

## Provenance and academic citation expectations

When re-using the frozen processed rows, cite:

1. This reproducibility repository: **https://github.com/Johnsonlijian/cfst-source-aware-validation**
   (plus the Zenodo DOI once issued).
2. The original public databases you used during reconstruction (commonly associated with **Thai et al.
   2019** for the Mendeley CFST database and **Denavit and Hajjar 2014** for the composite column
   database context — verify exact bibliographic entries against your manuscript’s reference list).

## Scope disclaimer (mechanics baselines and screening factors)

The transparent mechanics baselines in this study are **transparent numerical anchors** derived from
section mechanics quantities; they are **not** presented as calibrated design-code resistance equations.
Empirical **screening factors** (prediction reduction factors) are **component-level empirical margins**
estimated from pooled specimen residuals; they are **not** equivalent to AISC / EC4 / GB resistance
factors as used in codified design formats.
