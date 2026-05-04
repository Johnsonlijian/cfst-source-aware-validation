from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RAW = DATA / "raw"
INTERIM = DATA / "interim"
PROCESSED = DATA / "processed"
SPLITS = DATA / "splits"

MAIN_AXIAL_CSV = "cfst_axial_main_2715.csv"
ALL_COMPRESSION_CSV = "cfst_all_compression_sensitivity_3360.csv"

OUTPUTS = ROOT / "results"
FIGURES = OUTPUTS / "figures"
TABLES = OUTPUTS / "tables"
REPORTS = OUTPUTS / "reports"
BOOTSTRAP = OUTPUTS / "bootstrap"
CONFIGS = ROOT / "configs"


def ensure_dirs() -> None:
    for path in [RAW, INTERIM, PROCESSED, SPLITS, FIGURES, TABLES, REPORTS, BOOTSTRAP]:
        path.mkdir(parents=True, exist_ok=True)
