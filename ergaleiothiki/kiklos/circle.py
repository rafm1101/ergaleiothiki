import numpy as np
from numpy.typing import NDArray

from ergaleiothiki.tididi.validate_numerics import _validate_broadcastable
from ergaleiothiki.tididi.validate_numerics import _validate_non_negative
from ergaleiothiki.tididi.validate_numerics import _validate_notna_finite


def compass_polar_to_cartesian(
    angle: float | NDArray[np.floating], radius: float | NDArray[np.floating]
) -> tuple[NDArray[np.floating], NDArray[np.floating]]:
    """Convert compass polar coordinates to Cartesian coordinates with the angle measured in degrees.
    Find North, East, South and West mapped to 0°, 90°, 180° and 270° clockwise contrasting mathematical conventions.

    Parameters
    ----------
    angle
        Angle [°].
    radius
        Radius [any].

    Returns
    -------
    x
        Array for Cartesian coordinate value x of the converted angle and radius.
    y
        Array for Cartesian coordinate value y of the converted angle and radius.
    """
    _angle = np.asarray(angle, dtype=float)
    _radius = np.asarray(radius, dtype=float)

    _validate_notna_finite(_angle, "`angle`")
    _validate_notna_finite(_radius, "`radius`")
    _validate_non_negative(_radius, "`radius`")
    _validate_broadcastable(_angle, _radius, "`angle` and `radius`")

    _angle_rad = np.deg2rad(_angle)
    x = np.sin(_angle_rad) * _radius
    y = np.cos(_angle_rad) * _radius

    return x, y


def cartesian_to_compass_polar(
    x: float | NDArray[np.floating], y: float | NDArray[np.floating]
) -> tuple[NDArray[np.floating], NDArray[np.floating]]:
    """Convert Cartesian coordinates to compass polar coordinates with the angle measured in degrees.
    Find North, East, South and West mapped to 0°, 90°, 180° and 270° clockwise contrasting mathematical conventions.

    Parameters
    ----------
    x
        Array coordinate value x for Cartesian coordinate.
    y
        Array coordinate value y for Cartesian coordinate.

    Returns
    -------
    angle
        Array for the angle in degrees of the converted Cartesian coordinates x and y.
    radius
        Array for the radius of the converted Cartesian coordinates x and y.

    Notes
    -----
    1. (0, 0) is mapped to angle 0.0.
    """
    _x = np.asarray(x, dtype=float)
    _y = np.asarray(y, dtype=float)

    _validate_notna_finite(_x, "`x`")
    _validate_notna_finite(_y, "`y`")
    _validate_broadcastable(_x, _y, "`x` and `y`")

    angle = (270 - np.rad2deg(np.arctan2(-_y, -_x))) % 360
    radius = (_x**2 + _y**2) ** 0.5
    angle = _set_zero_masked_elements(angle, radius == 0.0)

    return angle, radius


def _set_zero_masked_elements(a: NDArray[np.floating], mask: NDArray[np.bool]) -> NDArray[np.floating]:
    if isinstance(a, (float, int)):
        a = 0.0 if mask else a
    elif isinstance(a, np.ndarray):
        a[mask] = 0
    else:
        raise TypeError("Type %s not respected! %s", type(a))
    return a
