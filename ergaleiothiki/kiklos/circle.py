import numpy as np
from numpy.typing import NDArray

from ergaleiothiki.tididi.validate_numerics import _validate_broadcastable
from ergaleiothiki.tididi.validate_numerics import _validate_non_negative
from ergaleiothiki.tididi.validate_numerics import _validate_notna_finite


def compass_polar_to_cartesian(
    angle: float | NDArray[np.floating], radius: float | NDArray[np.floating]
) -> tuple[NDArray[np.floating], NDArray[np.floating]]:
    """Convert geographical polar coordinates to Cartesian coordinates with the angle measured in degrees.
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
