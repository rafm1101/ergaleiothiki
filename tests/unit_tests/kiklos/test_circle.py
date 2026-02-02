import numpy as np
import pytest

from ergaleiothiki.kiklos.circle import cartesian_to_compass_polar
from ergaleiothiki.kiklos.circle import compass_polar_to_cartesian
from ergaleiothiki.kiklos.circle import degrees_to_sector
from ergaleiothiki.kiklos.circle import wind_uv_to_compass_polar


@pytest.mark.parametrize(
    "angle, radius, expected_shape",
    [
        (0, 1, ()),
        ([0, 90, 180, 270, 360], 1, (5,)),
        ([0, 90, 180, 270, 360], [1, 2, 3, 4, 5], (5,)),
    ],
)
def test_compass_polar_to_cartesian_returns_array(angle, radius, expected_shape):
    x, y = compass_polar_to_cartesian(angle, radius)
    assert isinstance(x, (np.ndarray, np.float64))
    assert isinstance(y, (np.ndarray, np.float64))
    assert x.shape == expected_shape
    assert y.shape == expected_shape


@pytest.mark.parametrize(
    "angle, radius, expected_radius",
    [
        ([0, 90, 180, 270, 360], 1, 1),
    ],
)
def test_compass_polar_to_cartesian_preserves_radius(angle, radius, expected_radius):
    x, y = compass_polar_to_cartesian(angle, radius)
    assert np.allclose(np.hypot(x, y), expected_radius)


@pytest.mark.parametrize(
    "angle, radius, expected_x, expected_y",
    [
        ([0, 90, 180, 270, 360], 1, [0, 1, 0, -1, 0], [1, 0, -1, 0, 1]),
    ],
)
def test_compass_polar_to_cartesian_circles(angle, radius, expected_x, expected_y):
    x, y = compass_polar_to_cartesian(angle, radius)
    assert np.allclose(x, expected_x)
    assert np.allclose(y, expected_y)


@pytest.mark.parametrize(
    "x, y, expected_shape",
    [(0, 1, ()), ([0, 1, -1], 1, (3,)), ([0, 1, 0, -1, 0], [1, 0, -1, 0, 0], (5,))],
)
def test_cartesian_to_compass_polar_returns_array(x, y, expected_shape):
    x, y = cartesian_to_compass_polar(x, y)
    assert isinstance(x, (np.ndarray, np.float64))
    assert isinstance(y, (np.ndarray, np.float64))
    assert x.shape == expected_shape
    assert y.shape == expected_shape


@pytest.mark.parametrize(
    "x, y, expected_radius",
    [([1, -1], 0, 1), (0, [1, -1], 1), (0, 0, 0), (1, 1, np.sqrt(2))],
)
def test_cartesian_to_compass_polar_preserves_radius(x, y, expected_radius):
    _, radius = cartesian_to_compass_polar(x, y)
    assert np.allclose(radius, expected_radius)


@pytest.mark.parametrize(
    "x, y, expected_angle, expected_radius",
    [
        ([0, 1, 0, -1, 0], [1, 0, -1, 0, 1], [0, 90, 180, 270, 0], 1),
    ],
)
def test_cartesian_to_compass_polar_circles(x, y, expected_angle, expected_radius):
    angle, radius = cartesian_to_compass_polar(x, y)
    assert np.allclose(angle, expected_angle)
    assert np.allclose(radius, expected_radius)


@pytest.mark.parametrize(
    "angles,n_sectors,expected",
    [
        (
            np.array([-365, -5, -15, 15, 15.1, 345, 345.1, 45]),
            12,
            (np.array([0, 0, 330, 0, 30, 330, 0, 30]), np.arange(0, 360, 30)),
        ),
        (np.array([30, 345]), 11, (np.array([32.72727273, 0]), np.arange(0, 360, 32.72727273))),
        ([np.nan], 12, ([np.nan], np.arange(0, 360, 30))),
        ([np.nan, 5], 12, ([np.nan, 0], np.arange(0, 360, 30))),
        ([np.inf, 5, -np.inf], 12, ([np.nan, 0, np.nan], np.arange(0, 360, 30))),
    ],
)
def test_degrees_to_sector(angles, n_sectors, expected):
    assigned_sector_centers, sector_centers = degrees_to_sector(angles, n_sectors=n_sectors)
    assert np.allclose(assigned_sector_centers, expected[0], equal_nan=True)
    assert np.allclose(sector_centers, expected[1])


def test_wind_uv_to_compass_polar_negates_cartesian_to_compass_polar():
    direction, speed = wind_uv_to_compass_polar(0.0, -1.0)
    assert np.allclose(direction, 0.0)
    assert np.allclose(speed, 1.0)
