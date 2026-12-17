"""Functions on the earth, built on the coordinate objects."""

from ergaleiothiki.atlas.earth import (
    EARTH_EQUATORIAL_RADIUS_KM,
    EARTH_MEAN_RADIUS_KM,
    EARTH_POLAR_RADIUS_KM,
    GeodesicDistance,
    compute_geodesic_distance,
    compute_haversine_distance,
    compute_planar_distance,
    compute_square_around_center,
)

__all__ = [
    "EARTH_EQUATORIAL_RADIUS_KM",
    "EARTH_MEAN_RADIUS_KM",
    "EARTH_POLAR_RADIUS_KM",
    "GeodesicDistance",
    "compute_geodesic_distance",
    "compute_haversine_distance",
    "compute_planar_distance",
    "compute_square_around_center",
]
