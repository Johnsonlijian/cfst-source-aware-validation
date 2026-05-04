"""Rebuild processed datasets from harmonized interim files (optional).

This public release ships frozen CSVs under data/processed/. Full reconstruction from
Mendeley/Denavit raw files is possible using the internal harmonization pipeline; those
raw spreadsheets are not redistributed here (see DATA_AVAILABILITY.md).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_b_rebuild.paths import INTERIM, PROCESSED, ensure_dirs  # noqa: E402


def main() -> None:
    ensure_dirs()
    interim = INTERIM / "available_sources_basic_filtered_v0.csv"
    if interim.is_file():
        print(
            "Interim file detected. To rebuild processed datasets, copy scripts from the "
            "internal harmonization pipeline or run freeze logic on this machine. "
            "This repository is validated against the shipped frozen CSVs."
        )
        print(f"Found: {interim}")
    else:
        print(
            "No interim harmonized CSV found. Using shipped frozen files:\n"
            f"  - {PROCESSED / 'cfst_axial_main_2715.csv'}\n"
            f"  - {PROCESSED / 'cfst_all_compression_sensitivity_3360.csv'}"
        )


if __name__ == "__main__":
    main()
