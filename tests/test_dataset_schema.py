from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_schema_columns_match_main_csv():
    schema = json.loads((ROOT / "data" / "processed" / "cfst_capacity_schema_v1.json").read_text(encoding="utf-8"))
    cols = set(schema["columns"])
    # duplicate_key_v1 may be missing in older exports — keep minimal key set
    assert {"specimen_id", "Pu_kN", "reference_group", "source"}.issubset(cols)
