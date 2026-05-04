# Data folder

## `processed/`

Frozen, author-generated CSVs used for the reported validation analyses:

- `cfst_axial_main_2715.csv` — main axial CFST subset (n = 2,715; 166 reference groups).
- `cfst_all_compression_sensitivity_3360.csv` — all-compression sensitivity subset (n = 3,360).
- `source_reference_groups.csv` — mapping of `reference_group` to primary `source` and specimen counts.
- `duplicate_keys_removed.csv` — duplicate rows removed in the v1 freeze (harmonized keys).
- `data_dictionary.csv` — column inventory aligned with `cfst_capacity_schema_v1.json`.
- `cfst_capacity_schema_v1.json` — schema notes for harmonized columns.

## `splits/`

Deterministic split definitions mirroring `sklearn` `KFold` / `GroupKFold` and LOSO logic

(random seed 20260429; see `src/paper_b_rebuild/validation_core.py`).

## `raw_inventory/`

Inventory-only metadata documenting local filenames and sizes observed during rebuild.

**Raw third-party spreadsheets are not redistributed in this repository** unless you separately
confirm license compatibility and add them under a private working copy.
