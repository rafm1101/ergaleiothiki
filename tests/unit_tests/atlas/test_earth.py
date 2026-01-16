import pytest

from ergaleiothiki.atlas._earth import _compute_geocentric_radius
from ergaleiothiki.atlas._earth import _compute_square_around_center
from ergaleiothiki.atlas._earth import _convert_length_of_arc_to_degrees


@pytest.mark.parametrize(
    "arc_length, radius, expected_degrees",
    [
        (0.0, 1.0, 0.0),
        (1.57, 1.0, 90),
        (3.141, 1.0, 180),
        (62.82, 10, 360),
    ],
)
def test_convert_length_of_arc_full_circle_returns_correct_values(arc_length, radius, expected_degrees):
    degrees = _convert_length_of_arc_to_degrees(arc_length, radius)
    assert degrees == pytest.approx(expected_degrees, 1e-3)


@pytest.mark.parametrize(
    "latitude, equatorial_radius, polar_radius, expected_radius",
    [
        (0.0, 1.0, 1.5, 1.0),
        (0.0, 2.0, 1.5, 2.0),
        (30.0, 2.0, 1.5, 1.93),
        (60.0, 2.0, 1.5, 1.703),
        (90.0, 2.0, 1.5, 1.5),
        (-30.0, 2.0, 1.5, 1.93),
        (-60.0, 2.0, 1.5, 1.703),
    ],
)
def test_geocentric_radius_at_equator_returns_correct_values(
    latitude, equatorial_radius, polar_radius, expected_radius
):
    radius = _compute_geocentric_radius(latitude, equatorial_radius, polar_radius)
    assert radius == pytest.approx(expected_radius, 1e-3)


@pytest.mark.parametrize(
    "latitude, longitude, radius_km, expected_square",
    [
        (50.0, 0.0, 111.0, (51.0, 1.554, 49.0, -1.554)),
        (50.0, 0.0, 1.1, (50.01, 0.0154, 49.99, -0.0154)),
        (0.0, 0.0, 111.25, (1.003, 1.0, -1.003, -1.0)),
    ],
)
def test_compute_square_around_center_preserves_geometry(latitude, longitude, radius_km, expected_square):
    west, east, south, north = _compute_square_around_center(latitude=latitude, longitude=longitude, radius=radius_km)
    assert all([north > latitude, south < latitude, north > south])
    assert all([west < longitude, east > longitude, east > west])
    assert (north - latitude) - (latitude - south) == pytest.approx(0.0)
    assert (east - longitude) - (longitude - west) == pytest.approx(0.0)


@pytest.mark.parametrize(
    "latitude, longitude, radius_km, expected_square",
    [
        (50.0, 0.0, 0.0, (50.0, 0.0, 50.0, 0.0)),
        (50.0, 0.0, 111.0, (51.0, 1.554, 49.0, -1.554)),
        (50.0, 0.0, 1.1, (50.01, 0.0154, 49.99, -0.0154)),
        (0.0, 0.0, 111.25, (1.003, 1.0, -1.003, -1.0)),
    ],
)
def test_compute_square_around_center_returns_correct_values(latitude, longitude, radius_km, expected_square):
    west, east, south, north = _compute_square_around_center(latitude=latitude, longitude=longitude, radius=radius_km)
    assert (north, east, south, west) == pytest.approx(expected_square, 1e-3)
