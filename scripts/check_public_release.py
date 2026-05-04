"""Scan repository text for common accidental secret patterns (best-effort)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_EXTENSIONS = {".md", ".py", ".yml", ".yaml", ".json", ".cff", ".csv", ".txt", ".toml"}
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "venv", "node_modules"}


def iter_files(base: Path):
    for p in base.rglob("*"):
        if not p.is_file():
            continue
        if p.name == "check_public_release.py" and "scripts" in p.parts:
            continue
        if p.suffix.lower() in TEXT_EXTENSIONS or p.name in {".zenodo.json", "CITATION.cff", "LICENSE"}:
            yield p


def main() -> int:
    patterns = [
        (r"[Rr]:\\Users\\", "Windows user path"),
        (r"C:\\Users\\", "Windows user path"),
        (r"/Users/", "macOS user path"),
        (r"/home/", "Linux home path"),
        (r"SynologyDrive", "Synology path"),
        (r"api[_-]?key\s*=", "possible API key"),
        (r"token\s*=", "possible token"),
        (r"password\s*=", "possible password"),
        (r"secret\s*=", "possible secret"),
    ]
    compiled = [(re.compile(p), label) for p, label in patterns]
    hits: list[str] = []
    for path in iter_files(ROOT):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for rx, label in compiled:
            if rx.search(text):
                hits.append(f"{label}: {path.relative_to(ROOT)}")
    if hits:
        print("Potential sensitive patterns detected:")
        for h in sorted(set(hits)):
            print(" -", h)
        return 1
    print("No high-confidence sensitive path/token patterns detected in text files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
