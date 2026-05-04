from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_b_rebuild.validation_core import run_validation_predictions_only  # noqa: E402


def main() -> None:
    run_validation_predictions_only()


if __name__ == "__main__":
    main()
