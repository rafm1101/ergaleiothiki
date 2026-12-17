"""Functions on the earth for the coordinate objects (ADR 0003). The maths is in `ergaleiothiki.geodesy`."""

import typing

from ergaleiothiki import geodesy
from ergaleiothiki.perdix.coordinates import LocationCCS, LocationGCS, ellipsoid_of

EARTH_EQUATORIAL_RADIUS_KM = 6378.137
"""Radii in [km] of the WGS 84 ellipsoid."""
EARTH_POLAR_RADIUS_KM = 6356.7523
EARTH_MEAN_RADIUS_KM = 6371.0088
M_PER_KM = 1000.0


class GeodesicDistance(typing.NamedTuple):
    """A distance on the ellipsoid and how it was obtained."""

    km: float
    method: typing.Literal["vincenty", "haversine"]
    """`haversine` if Vincenty's iteration did not converge (nearly antipodal points)."""


def _as_location(location: LocationGCS | dict) -> LocationGCS:
    return LocationGCS(**location) if isinstance(location, dict) else location


def compute_square_around_center(
    location: LocationGCS | dict,
    radius: float,
    equatorial_radius: float | None = None,
    polar_radius: float | None = None,
    ellipsoid: str | None = None,
) -> geodesy.Edges:
    """Compute the edges of the box around a center (ADR 0003).

    The north and south edges are `radius` away along the meridian, the east and west edges along the parallel of the
    center.

    Parameters
    ----------
    location
        `LocationGCS` or a dictionary with its fields.
    radius
        Half the side of the box [km].
    equatorial_radius
        Equatorial radius [km] of a custom ellipsoid; use together with `polar_radius`.
    polar_radius
        Polar radius [km] of a custom ellipsoid; use together with `equatorial_radius`.
    ellipsoid
        Short form of the ellipsoid, for example `GRS80`. By default the ellipsoid of the CRS of `location`.

    Returns
    -------
    edges
        West, east, south and north [degrees], in this order.

    Raises
    ------
    ValueError
        If only one of the two radii is given, or if the ellipsoid is neither given nor known for the CRS.
    """
    location = _as_location(location)
    if (equatorial_radius is None) != (polar_radius is None):
        raise ValueError("Give both `equatorial_radius` and `polar_radius`, or neither.")
    if equatorial_radius is not None and polar_radius is not None:
        shape = geodesy.Ellipsoid("custom", equatorial_radius * M_PER_KM, 1 - polar_radius / equatorial_radius)
    else:
        shape = ellipsoid_of(location.crs, ellipsoid)
    return geodesy.box_edges(
        latitude=location.latitude,
        longitude=location.longitude,
        half_meridional_m=radius * M_PER_KM,
        half_zonal_m=radius * M_PER_KM,
        ellipsoid=shape,
    )


def compute_haversine_distance(
    location_1: LocationGCS | dict, location_2: LocationGCS | dict, radius: float = EARTH_MEAN_RADIUS_KM
) -> float:
    """Compute the great circle distance on a sphere between two points specified in decimal degrees.

    This is an approximation: against the ellipsoid it is off by up to 0.56 %. See `compute_geodesic_distance`.

    Parameters
    ----------
    location_1
        `LocationGCS` or dictionary of the first location in decimal degrees.
    location_2
        `LocationGCS` or dictionary of the second location in decimal degrees.
    radius
        Radius of the sphere. Defaults to the earth's mean radius [km].

    Returns
    -------
    distance
        Distance of the two points on the sphere in the unit of `radius`.
    """
    location_1, location_2 = _as_location(location_1), _as_location(location_2)
    return geodesy.haversine_distance(
        location_1.latitude, location_1.longitude, location_2.latitude, location_2.longitude, radius_m=radius
    )


def compute_geodesic_distance(
    location_1: LocationGCS | dict, location_2: LocationGCS | dict, ellipsoid: str | None = None
) -> GeodesicDistance:
    """Compute the shortest distance on the ellipsoid between two points (Vincenty's inverse formula).

    Parameters
    ----------
    location_1
        `LocationGCS` or dictionary of the first location in decimal degrees.
    location_2
        `LocationGCS` or dictionary of the second location in decimal degrees.
    ellipsoid
        Short form of the ellipsoid. By default the ellipsoid of the CRS of the locations.

    Returns
    -------
    distance
        Distance [km] and the method. For nearly antipodal points the iteration does not converge and the haversine
        distance is returned, with `method` set to `haversine`.

    Raises
    ------
    ValueError
        If the locations have different CRSs, or if the ellipsoid is neither given nor known for the CRS.
    """
    location_1, location_2 = _as_location(location_1), _as_location(location_2)
    if location_1.crs != location_2.crs:
        raise ValueError(f"The locations have different CRSs: EPSG:{location_1.crs} and EPSG:{location_2.crs}.")
    result = geodesy.geodesic_distance(
        location_1.latitude,
        location_1.longitude,
        location_2.latitude,
        location_2.longitude,
        ellipsoid_of(location_1.crs, ellipsoid),
    )
    return GeodesicDistance(result.metres / M_PER_KM, result.method)


def compute_planar_distance(location_1: LocationCCS, location_2: LocationCCS) -> float:
    """Compute the straight distance in the plane between two projected points.

    Parameters
    ----------
    location_1
        First location.
    location_2
        Second location.

    Returns
    -------
    distance
        Distance in the unit of the CRS (metres for UTM and Gauss-Krueger). It is not the distance on the ground.

    Raises
    ------
    ValueError
        If the locations have different CRSs.
    """
    if location_1.crs != location_2.crs:
        raise ValueError(f"The locations have different CRSs: EPSG:{location_1.crs} and EPSG:{location_2.crs}.")
    return float(
        ((location_1.northing - location_2.northing) ** 2 + (location_1.easting - location_2.easting) ** 2) ** 0.5
    )
