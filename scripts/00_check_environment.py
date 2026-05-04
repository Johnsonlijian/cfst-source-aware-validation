from __future__ import annotations

import importlib.util
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_b_rebuild.paths import REPORTS, ensure_dirs  # noqa: E402

PACKAGES = [
    "pandas",
    "numpy",
    "sklearn",
    "scipy",
    "matplotlib",
    "seaborn",
    "yaml",
]


def main() -> None:
    ensure_dirs()
    available = {}
    for name in PACKAGES:
        spec_name = "sklearn" if name == "sklearn" else name
        available[name] = importlib.util.find_spec(spec_name) is not None
    report = {
        "python": sys.version,
        "platform": platform.platform(),
        "packages_available": available,
    }
    out = REPORTS / "environment.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
