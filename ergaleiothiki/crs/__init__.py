"""What is known about EPSG codes, from a small table (ADR 0002)."""

from ergaleiothiki.crs.table import KIND_GEOGRAPHIC, KIND_PROJECTED, CrsInfo, describe, load_table

__all__ = [
    "KIND_GEOGRAPHIC",
    "KIND_PROJECTED",
    "CrsInfo",
    "describe",
    "load_table",
]
