"""Characterisation of the public functions of `atlas.earth` (WP0.5, updated in WP5: the box follows ADR 0003)."""

import pytest

from ergaleiothiki.atlas import compute_haversine_distance, compute_square_around_center
from ergaleiothiki.perdix import LocationGCS


def test_square_around_center_returns_west_east_south_north():
    """The tuple order differs from AreaGCS (north, east, south, west) and from shapely (west, south, east, north)."""
    west, east, south, north = compute_square_around_center(LocationGCS(52.0, 13.0), radius=10)
    assert (west, east, south, north) == pytest.approx(
        (12.854392998358403, 13.145607001641597, 51.9101270679619, 52.0898729320381), rel=1e-12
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
