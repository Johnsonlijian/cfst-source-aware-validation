from __future__ import annotations

import math


def to_float(value):
    try:
        if value is None or (isinstance(value, float) and math.isnan(value)):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def length_to_mm(value, unit: str | None, base_mm: float | None = None):
    value = to_float(value)
    if value is None:
        return None
    unit = (unit or "mm").strip().lower()
    if unit in {"mm", "millimeter", "millimeters"}:
        return value
    if unit in {"cm", "centimeter", "centimeters"}:
        return value * 10.0
    if unit in {"m", "meter", "meters"}:
        return value * 1000.0
    if unit in {"in", "inch", "inches"}:
        return value * 25.4
    if unit.startswith("ratio_"):
        return value * base_mm if base_mm is not None else None
    return value


def stress_to_mpa(value, unit: str | None):
    value = to_float(value)
    if value is None:
        return None
    unit = (unit or "mpa").strip().lower()
    if unit in {"mpa", "n/mm2", "n/mm^2"}:
        return value
    if unit in {"kpa"}:
        return value / 1000.0
    if unit in {"psi"}:
        return value * 0.006894757
    if unit in {"ksi"}:
        return value * 6.894757
    if unit in {"kgscm", "kg/cm2", "kg/cm^2"}:
        return value * 0.0980665
    if unit in {"tscm", "tonne/cm2", "tonne/cm^2"}:
        return value * 98.0665
    if unit in {"longton/in^2", "longton/in2"}:
        return value * 15.4443
    return value


def force_to_kn(value, unit: str | None):
    value = to_float(value)
    if value is None:
        return None
    unit = (unit or "kn").strip().lower()
    if unit in {"kn", "kilonewton", "kilonewtons"}:
        return value
    if unit in {"mn", "meganewton", "meganewtons"}:
        return value * 1000.0
    if unit in {"kips", "kip"}:
        return value * 4.4482216153
    if unit in {"lbf", "lb", "pound", "pounds"}:
        return value * 0.0044482216153
    if unit in {"tonne", "tonnes", "metric_ton", "metric_tons"}:
        return value * 9.80665
    if unit in {"longton", "longtons", "long_ton", "long_tons"}:
        return value * 9.964016384
    if unit in {"n"}:
        return value / 1000.0
    return value
