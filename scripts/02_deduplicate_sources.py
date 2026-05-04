"""Document exact-duplicate removal; removed keys are in duplicate_keys_removed.csv."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_b_rebuild.paths import PROCESSED, ensure_dirs  # noqa: E402


def main() -> None:
    ensure_dirs()
    removed = PROCESSED / "duplicate_keys_removed.csv"
    if removed.is_file():
        print(f"Deduplication log is frozen at: {removed}")
    else:
        print("Missing duplicate_keys_removed.csv — run dataset freeze or restore from release archive.")


if __name__ == "__main__":
    main()
