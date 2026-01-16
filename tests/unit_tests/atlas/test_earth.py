import pytest

from ergaleiothiki.atlas._earth import _compute_geocentric_radius
from ergaleiothiki.atlas._earth import _compute_square_around_center
from ergaleiothiki.atlas._earth import _convert_length_of_arc_to_degrees


@pytest.mark.parametrize(
    "arc_length, radius, expected_degrees",
    [(0.0, 1.0, 0.0), (1.57080, 1.0, 90), (3.14159, 1.0, 180), (62.8319, 10, 360)],
)
def test_convert_length_of_arc_to_degrees_returns_correct_values(arc_length, radius, expected_degrees):
    degrees = _convert_length_of_arc_to_degrees(arc_length, radius)
    assert degrees == pytest.approx(expected_degrees, abs=1e-3)


@pytest.mark.parametrize(
    "latitude, equatorial_radius, polar_radius",
    [(0.0, 2.0, 1.5), (30.0, 2.0, 1.5), (60.0, 2.0, 1.5), (90.0, 2.0, 1.5)],
)
def test_compute_geocentric_radius_geometry(latitude, equatorial_radius, polar_radius):
    radius = _compute_geocentric_radius(latitude, equatorial_radius, polar_radius)
    radius_south = _compute_geocentric_radius(-latitude, equatorial_radius, polar_radius)
    assert polar_radius <= radius <= equatorial_radius
    assert abs(radius - radius_south) == pytest.approx(0.0, abs=1e-3)


@pytest.mark.parametrize(
    "latitude, equatorial_radius, polar_radius, expected_radius",
    [
        (0.0, 1.0, 1.5, 1.0),
        (0.0, 2.0, 1.5, 2.0),
        (30.0, 2.0, 1.5, 1.93),
        (60.0, 2.0, 1.5, 1.703),
        (90.0, 2.0, 1.5, 1.5),
    ],
)
def test_compute_geocentric_radius_returns_correct_values(latitude, equatorial_radius, polar_radius, expected_radius):
    radius = _compute_geocentric_radius(latitude, equatorial_radius, polar_radius)
    assert radius == pytest.approx(expected_radius, 1e-3)


@pytest.mark.parametrize(
    "latitude, longitude, radius_km",
    [(50.0, 0.0, 111.0), (50.0, 0.0, 1.1), (0.0, 0.0, 111.25)],
)
def test_compute_square_around_center_preserves_geometry(latitude, longitude, radius_km):
    west, east, south, north = _compute_square_around_center(latitude=latitude, longitude=longitude, radius=radius_km)
    assert south <= latitude <= north
    assert west <= longitude <= east
    assert (north - latitude) == pytest.approx(latitude - south)
    assert (east - longitude) == pytest.approx(longitude - west)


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
    assert (north, east, south, west) == pytest.approx(expected_square, abs=1e-3)
