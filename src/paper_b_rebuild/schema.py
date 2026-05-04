"""Shared schema names for the rebuilt CFST dataset."""

REQUIRED_COLUMNS = [
    "specimen_id",
    "source",
    "campaign_or_reference",
    "section_type",
    "D_mm",
    "t_mm",
    "L_mm",
    "fy_MPa",
    "fc_MPa",
    "Pu_kN",
]

OPTIONAL_COLUMNS = [
    "eccentricity_mm",
    "shape_raw",
    "source_row_id",
    "notes",
]

DERIVED_COLUMNS = [
    "D_over_t",
    "L_over_D",
    "steel_area_mm2",
    "concrete_area_mm2",
    "confinement_index",
]
