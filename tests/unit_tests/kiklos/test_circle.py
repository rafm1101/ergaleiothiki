import numpy as np
import pytest

from ergaleiothiki.kiklos.circle import cartesian_to_compass_polar
from ergaleiothiki.kiklos.circle import compass_polar_to_cartesian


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
