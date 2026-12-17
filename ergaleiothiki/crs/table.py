"""What is known about EPSG codes, from a small table (ADR 0002). Standard library only.

A CRS is an EPSG integer. `describe(code)` returns what the table says about it; for a code the table does not know,
every property is `None` and nothing is raised.
"""

import dataclasses
import functools
import importlib.resources
import json
import typing

TABLE_FILE = "crs_table.json"
"""Name of the table inside this package."""
KIND_GEOGRAPHIC = "geographic"
KIND_PROJECTED = "projected"
UTM_ZONE_WIDTH_DEG = 6
GK_ZONE_WIDTH_DEG = 3
UTM_FALSE_EASTING_M = 500_000.0
ZONE_PREFIX_STEP_M = 1_000_000.0


@dataclasses.dataclass(frozen=True, slots=True)
class CrsInfo:
    """What the table says about one EPSG code. Every field except `code` is `None` for an unknown code."""

    code: int
    kind: str | None = None
    """`geographic` or `projected`."""
    family: str | None = None
    """`GCS`, `UTM` or `GK` (Gauss-Krueger)."""
    ellipsoid: str | None = None
    """Short form, for example `GRS80`; see `ergaleiothiki.geodesy.ELLIPSOIDS`."""
    axes: str | None = None
    """Order of the coordinates the code defines: `lat,lon`, `e,n` or `n,e`."""
    zone: int | None = None
    hemisphere: str | None = None
    """`N` or `S`."""
    zone_prefix: bool | None = None
    """Whether the easting carries the zone number as a prefix (`32 367917`)."""
    note: str | None = None
    """Relation to a similar code, for example "similar to 25832 but with coordinates switched"."""

    @property
    def is_known(self) -> bool:
        """Whether the table has an entry for the code."""
        return self.kind is not None

    @property
    def central_meridian(self) -> float | None:
        """Central meridian of the zone [degrees], for UTM and Gauss-Krueger."""
        if self.zone is None:
            return None
        if self.family == "UTM":
            return float(UTM_ZONE_WIDTH_DEG * self.zone - 183)
        if self.family == "GK":
            return float(GK_ZONE_WIDTH_DEG * self.zone)
        return None

    @property
    def central_easting(self) -> float | None:
        """Easting of the central meridian [m], including the zone prefix if the code has one."""
        if self.zone is None or self.family not in ("UTM", "GK"):
            return None
        prefix = self.zone * ZONE_PREFIX_STEP_M if self.zone_prefix else 0.0
        return prefix + UTM_FALSE_EASTING_M


@functools.cache
def load_table() -> dict[str, typing.Any]:
    """Read the table from the package data, once.

    Returns
    -------
    table
        The parsed JSON: `rows` by code and `rules` for regular families.
    """
    text = importlib.resources.files(__package__).joinpath(TABLE_FILE).read_text(encoding="utf-8")
    return typing.cast("dict[str, typing.Any]", json.loads(text))


def describe(code: int) -> CrsInfo:
    """Say what is known about an EPSG code.

    Parameters
    ----------
    code
        EPSG code as an integer.

    Returns
    -------
    info
        The entry. For a code that is in no row and no rule only `code` is set.

    Raises
    ------
    TypeError
        If `code` is not an integer (a `bool` does not count).
    """
    if isinstance(code, bool) or not isinstance(code, int):
        raise TypeError(f"An EPSG code is an integer, got {code!r}.")
    table = load_table()
    row = table["rows"].get(str(code))
    if row is not None:
        return CrsInfo(code=code, **_fields(row))
    for rule in table["rules"]:
        if rule["first"] <= code <= rule["last"]:
            fields = _fields(rule)
            fields["zone"] = code - rule["zone_offset"]
            if "{counterpart}" in (fields.get("note") or ""):
                fields["note"] = fields["note"].format(counterpart=code + rule["counterpart_offset"])
            return CrsInfo(code=code, **fields)
    return CrsInfo(code=code)


def _fields(entry: dict[str, typing.Any]) -> dict[str, typing.Any]:
    names = {field.name for field in dataclasses.fields(CrsInfo)} - {"code"}
    return {key: value for key, value in entry.items() if key in names}
