"""Characterisation tests: pin the behaviour that exists today (WP0.5).

Tests that pass describe current behaviour and must keep passing unless a work package changes it on purpose.
Tests marked `xfail(strict=True)` describe the intended behaviour and name the task that fixes it. When that
task lands, the test starts to pass, strict mode fails it, and the marker is removed.
"""

import ast
import pathlib
import subprocess
import sys

import pytest

from ergaleiothiki.atlas import compute_haversine_distance, compute_square_around_center
from ergaleiothiki.perdix import AreaCCS, AreaCCSFactory, AreaGCS, AreaGCSFactory, LocationCCS, LocationGCS

PACKAGE_DIR = pathlib.Path(__file__).resolve().parents[1] / "ergaleiothiki"


# --- Packaging ------------------------------------------------------------------------------------------------------


def test_runtime_imports_are_standard_library_only():
    """The complete check behind the import-linter contract, which can only list known packages."""
    stdlib = set(sys.stdlib_module_names) | {"ergaleiothiki", "numpy"}
    offenders = {}
    for path in PACKAGE_DIR.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = []
            if isinstance(node, ast.Import):
                names = [alias.name.split(".")[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names = [node.module.split(".")[0]]
            for name in names:
                if name not in stdlib:
                    offenders.setdefault(str(path.relative_to(PACKAGE_DIR)), set()).add(name)
    assert not offenders


@pytest.mark.parametrize(
    "module",
    [
        "ergaleiothiki.atlas",
        "ergaleiothiki.atlas.earth",
        "ergaleiothiki.atlas._earth",
        "ergaleiothiki.perdix",
        "ergaleiothiki.perdix.coordinates",
    ],
)
def test_module_imports_first_in_a_fresh_interpreter(module):
    """atlas and perdix import each other; a cycle can make the outcome depend on the first import (WP5.1)."""
    result = subprocess.run(
        [sys.executable, "-c", f"import {module}"], capture_output=True, text=True, cwd=PACKAGE_DIR.parent, check=False
    )
    assert result.returncode == 0, result.stderr[-500:]


# --- Box creation ---------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("latitude", "north", "east", "south", "west"),
    [
        (0.0, 0.09013372994427096, 13.089831528411953, -0.09013372994427096, 12.910168471588047),
        (52.0, 52.09013372994427, 13.146214031701174, 51.90986627005573, 12.853785968298826),
        (80.0, 80.09013372994427, 13.519006385168726, 79.90986627005573, 12.480993614831274),
        (-33.0, -32.90986627005573, 13.107217821947556, -33.09013372994427, 12.892782178052444),
    ],
)
def test_from_center_values(latitude, north, east, south, west):
    area = AreaGCSFactory.from_center(LocationGCS(latitude, 13.0), radius_km=10)
    assert (area.north, area.east, area.south, area.west) == pytest.approx((north, east, south, west), rel=1e-12)


def test_from_boxlength_uses_half_the_extent_per_direction():
    area = AreaGCSFactory.from_boxlength(LocationGCS(52.0, 13.0), meridional_km=10, zonal_km=20)
    assert area.north == pytest.approx(52.045066864972135, rel=1e-12)
    assert area.south == pytest.approx(51.954933135027865, rel=1e-12)
    assert area.east == pytest.approx(13.146214031701174, rel=1e-12)  # same as radius 10 km
    assert area.west == pytest.approx(12.853785968298826, rel=1e-12)


def test_square_around_center_returns_west_east_south_north():
    """The tuple order differs from AreaGCS (north, east, south, west) and from shapely (west, south, east, north)."""
    west, east, south, north = compute_square_around_center(LocationGCS(52.0, 13.0), radius=10)
    assert (west, east, south, north) == pytest.approx(
        (12.853785968298826, 13.146214031701174, 51.90986627005573, 52.09013372994427), rel=1e-12
    )


def test_square_around_center_accepts_a_dict():
    as_dict = compute_square_around_center({"latitude": 52.0, "longitude": 13.0}, radius=10)
    assert as_dict == compute_square_around_center(LocationGCS(52.0, 13.0), radius=10)


def test_haversine_distance():
    one_degree = compute_haversine_distance(LocationGCS(0, 0), LocationGCS(1, 0))
    assert one_degree == pytest.approx(111.19508, abs=1e-4)
    berlin_paris = compute_haversine_distance(
        {"latitude": 52.5, "longitude": 13.4}, {"latitude": 48.85, "longitude": 2.35}
    )
    assert berlin_paris == pytest.approx(876.8, abs=0.1)


def test_from_vertices_accepts_any_diagonal():
    area = AreaGCSFactory.from_vertices(LocationGCS(52, 14), LocationGCS(51, 13))
    assert area == AreaGCS(north=52, east=14, south=51, west=13)


def test_ccs_factories_work_on_plain_metres():
    centre = LocationCCS(northing=5_700_000, easting=400_000, zone=32)
    area = AreaCCSFactory.from_boxlength(centre, meridional_km=2, zonal_km=4)
    assert area == AreaCCS(north=5_701_000, east=402_000, south=5_699_000, west=398_000, zone=32)
    assert AreaCCSFactory.from_center(centre, radius_km=1).east == 401_000


def test_ccs_vertices_in_different_zones_are_rejected():
    with pytest.raises(ValueError, match="same zone"):
        AreaCCSFactory.from_vertices(LocationCCS(1, 2, zone=32), LocationCCS(3, 4, zone=33))


def test_objects_are_frozen():
    with pytest.raises(AttributeError):
        LocationGCS(1, 2).latitude = 3  # type: ignore[misc]


# --- Known defects (intended behaviour, marked until fixed) --------------------------------------------------------


@pytest.mark.xfail(strict=True, reason="WP5.3: AreaGCS is not validated; north below south is accepted")
def test_inverted_area_is_rejected():
    with pytest.raises(ValueError):
        AreaGCS(north=-10, east=0, south=10, west=0)


@pytest.mark.xfail(strict=True, reason="WP5.3: latitudes beyond 90 degrees are accepted")
def test_latitude_out_of_range_is_rejected():
    with pytest.raises(ValueError):
        LocationGCS(latitude=95, longitude=0)


@pytest.mark.xfail(strict=True, reason="WP5.5: __str__ prints N and E for negative values")
def test_string_uses_hemisphere_letters():
    assert "S" in str(LocationGCS(-10, -20)) and "W" in str(LocationGCS(-10, -20))


@pytest.mark.xfail(strict=True, reason="WP5.5: to_string labels the easting 'Longitude'")
def test_ccs_to_string_labels_the_easting():
    assert "Easting" in LocationCCS(5_700_000, 400_000, 32).to_string()
