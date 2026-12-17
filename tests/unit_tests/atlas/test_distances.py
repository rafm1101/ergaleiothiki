"""Distances and the box function of `atlas` (WP5.6, WP5.9, ADR 0003)."""

import pytest

from ergaleiothiki.atlas import (
    compute_geodesic_distance,
    compute_haversine_distance,
    compute_planar_distance,
    compute_square_around_center,
)
from ergaleiothiki.perdix import LocationCCS, LocationGCS


def test_geodesic_distance_is_in_km_and_beats_the_sphere():
    berlin, paris = LocationGCS(52.5, 13.4), LocationGCS(48.85, 2.35)
    geodesic = compute_geodesic_distance(berlin, paris)
    assert geodesic.method == "vincenty"
    assert geodesic.km == pytest.approx(879.03539, abs=1e-5)
    assert abs(geodesic.km - compute_haversine_distance(berlin, paris)) < 3.0


def test_geodesic_distance_accepts_dictionaries_and_names_the_method_near_antipodes():
    result = compute_geodesic_distance({"latitude": 0, "longitude": 0}, {"latitude": 0.5, "longitude": 179.7})
    assert result.method == "haversine"
    assert result.km == pytest.approx(19_950, rel=0.01)


def test_geodesic_distance_refuses_mixed_crs_and_unknown_ellipsoids():
    with pytest.raises(ValueError, match="different CRSs"):
        compute_geodesic_distance(LocationGCS(1, 1, crs=4326), LocationGCS(2, 2, crs=4258))
    with pytest.raises(ValueError, match="ellipsoid"):
        compute_geodesic_distance(LocationGCS(1, 1, crs=2056), LocationGCS(2, 2, crs=2056))
    assert compute_geodesic_distance(LocationGCS(1, 1, crs=2056), LocationGCS(2, 2, crs=2056), "WGS84").km > 0


def test_planar_distance_is_in_the_unit_of_the_crs():
    one, two = LocationCCS(5_800_000, 360_000, 25833), LocationCCS(5_800_300, 360_400, 25833)
    assert compute_planar_distance(one, two) == pytest.approx(500.0)
    with pytest.raises(ValueError, match="different CRSs"):
        compute_planar_distance(one, LocationCCS(5_800_300, 360_400, 25832))


def test_the_box_function_accepts_a_custom_ellipsoid_as_before():
    wgs84 = compute_square_around_center(LocationGCS(52, 13), radius=10)
    custom = compute_square_around_center(
        LocationGCS(52, 13), radius=10, equatorial_radius=6378.137, polar_radius=6356.7523
    )
    assert custom == pytest.approx(wgs84, abs=1e-6)
    sphere = compute_square_around_center(LocationGCS(52, 13), radius=10, equatorial_radius=6371.0, polar_radius=6371.0)
    assert sphere.north != wgs84.north
    with pytest.raises(ValueError, match="both"):
        compute_square_around_center(LocationGCS(52, 13), radius=10, equatorial_radius=6378.137)


def test_the_box_function_returns_a_named_tuple_in_the_old_order():
    edges = compute_square_around_center(LocationGCS(52, 13), radius=10)
    west, east, south, north = edges
    assert (edges.west, edges.east, edges.south, edges.north) == (west, east, south, north)
    assert west < 13 < east
    assert south < 52 < north
