"""Geodesy on an ellipsoid: radii of curvature, box edges and distances. Standard library only (ADR 0003).

Lengths are in metres and angles in degrees unless a name says otherwise. This module is a leaf: it imports nothing
from the rest of the package.
"""

import dataclasses
import math
import typing

MEAN_RADIUS_M = 6371008.8
"""Mean radius of the earth [m] for the spherical approximations."""
MAX_LATITUDE_DEG = 90.0
VINCENTY_MAX_ITERATIONS = 200
VINCENTY_TOLERANCE = 1e-12
"""Change of the auxiliary longitude [rad] below which Vincenty's iteration counts as converged."""


@dataclasses.dataclass(frozen=True, slots=True)
class Ellipsoid:
    """A reference ellipsoid."""

    name: str
    """Short form, for example `WGS84`."""
    semi_major_m: float
    """Equatorial radius [m]."""
    flattening: float
    """Flattening `(a - b) / a`."""

    @property
    def semi_minor_m(self) -> float:
        """Polar radius [m]."""
        return self.semi_major_m * (1 - self.flattening)

    @property
    def eccentricity_squared(self) -> float:
        """First eccentricity squared."""
        return self.flattening * (2 - self.flattening)


ELLIPSOIDS: dict[str, Ellipsoid] = {
    ellipsoid.name: ellipsoid
    for ellipsoid in (
        Ellipsoid("WGS84", 6378137.0, 1 / 298.257223563),
        Ellipsoid("GRS80", 6378137.0, 1 / 298.257222101),
        Ellipsoid("WGS72", 6378135.0, 1 / 298.26),
        Ellipsoid("Bessel1841", 6377397.155, 1 / 299.1528128),
    )
}
"""The ellipsoids named in the CRS table, by short form."""


class Edges(typing.NamedTuple):
    """Edges of a box in latitude and longitude [degrees], in the order the earth functions have always returned."""

    west: float
    east: float
    south: float
    north: float


class Distance(typing.NamedTuple):
    """A distance and how it was obtained."""

    metres: float
    method: typing.Literal["vincenty", "haversine"]
    """`haversine` if Vincenty's iteration did not converge (nearly antipodal points)."""


def get_ellipsoid(name: str) -> Ellipsoid:
    """Look up an ellipsoid by its short form.

    Parameters
    ----------
    name
        For example `WGS84`, `GRS80`, `WGS72` or `Bessel1841`.

    Returns
    -------
    ellipsoid
        The ellipsoid.

    Raises
    ------
    ValueError
        If the name is not known.
    """
    try:
        return ELLIPSOIDS[name]
    except KeyError:
        raise ValueError(f"Unknown ellipsoid {name!r}. Known: {sorted(ELLIPSOIDS)}.") from None


def meridional_radius(latitude: float, ellipsoid: Ellipsoid) -> float:
    """Radius of curvature of the meridian at a latitude.

    Parameters
    ----------
    latitude
        Latitude [degrees].
    ellipsoid
        The reference ellipsoid.

    Returns
    -------
    radius
        `M` [m]: the length of a meridian arc per radian.
    """
    sin_squared = math.sin(math.radians(latitude)) ** 2
    e2 = ellipsoid.eccentricity_squared
    return ellipsoid.semi_major_m * (1 - e2) / (1 - e2 * sin_squared) ** 1.5


def prime_vertical_radius(latitude: float, ellipsoid: Ellipsoid) -> float:
    """Radius of curvature of the prime vertical at a latitude.

    Parameters
    ----------
    latitude
        Latitude [degrees].
    ellipsoid
        The reference ellipsoid.

    Returns
    -------
    radius
        `N` [m]; the radius of the parallel is `N cos(latitude)`.
    """
    sin_squared = math.sin(math.radians(latitude)) ** 2
    return ellipsoid.semi_major_m / math.sqrt(1 - ellipsoid.eccentricity_squared * sin_squared)


def latitude_offset(latitude: float, distance_m: float, ellipsoid: Ellipsoid) -> float:
    """Latitude difference that corresponds to a distance along the meridian.

    The meridional radius is taken at the middle of the arc (three iterations), which keeps the error below 0.2 m for
    distances up to 200 km (`spikes/geodesy-accuracy.md`).

    Parameters
    ----------
    latitude
        Latitude where the arc starts [degrees].
    distance_m
        Length of the arc [m]; negative values go south.
    ellipsoid
        The reference ellipsoid.

    Returns
    -------
    offset
        Latitude difference [degrees].
    """
    offset = math.degrees(distance_m / meridional_radius(latitude, ellipsoid))
    for _ in range(3):
        offset = math.degrees(distance_m / meridional_radius(latitude + offset / 2, ellipsoid))
    return offset


def longitude_offset(latitude: float, distance_m: float, ellipsoid: Ellipsoid) -> float:
    """Longitude difference that corresponds to a distance along the parallel.

    Parameters
    ----------
    latitude
        Latitude of the parallel [degrees].
    distance_m
        Length of the arc [m]; negative values go west.
    ellipsoid
        The reference ellipsoid.

    Returns
    -------
    offset
        Longitude difference [degrees].

    Raises
    ------
    ValueError
        At the poles, where a parallel has no length.
    """
    if abs(latitude) >= MAX_LATITUDE_DEG:
        raise ValueError(f"A parallel at latitude {latitude} has no length.")
    radius = prime_vertical_radius(latitude, ellipsoid) * math.cos(math.radians(latitude))
    return math.degrees(distance_m / radius)


def box_edges(
    latitude: float,
    longitude: float,
    half_meridional_m: float,
    half_zonal_m: float,
    ellipsoid: Ellipsoid,
) -> Edges:
    """Edges of the box around a centre (ADR 0003).

    The north and south edges are `half_meridional_m` away along the meridian, the east and west edges
    `half_zonal_m` away along the parallel of the centre.

    Parameters
    ----------
    latitude
        Latitude of the centre [degrees].
    longitude
        Longitude of the centre [degrees].
    half_meridional_m
        Half the north-south extent [m].
    half_zonal_m
        Half the east-west extent [m].
    ellipsoid
        The reference ellipsoid.

    Returns
    -------
    edges
        West, east, south and north [degrees].
    """
    north_south = latitude_offset(latitude, half_meridional_m, ellipsoid)
    east_west = longitude_offset(latitude, half_zonal_m, ellipsoid)
    return Edges(
        west=longitude - east_west,
        east=longitude + east_west,
        south=latitude - north_south,
        north=latitude + north_south,
    )


def haversine_distance(
    latitude_1: float, longitude_1: float, latitude_2: float, longitude_2: float, radius_m: float = MEAN_RADIUS_M
) -> float:
    """Great-circle distance on a sphere.

    Parameters
    ----------
    latitude_1
        Latitude of the first point [degrees].
    longitude_1
        Longitude of the first point [degrees].
    latitude_2
        Latitude of the second point [degrees].
    longitude_2
        Longitude of the second point [degrees].
    radius_m
        Radius of the sphere [m].

    Returns
    -------
    distance
        Distance [m]. Against the ellipsoid it is off by up to 0.56 %.
    """
    phi_1, phi_2 = math.radians(latitude_1), math.radians(latitude_2)
    delta_phi = phi_2 - phi_1
    delta_lambda = math.radians(longitude_2 - longitude_1)
    a = math.sin(delta_phi / 2) ** 2 + math.cos(phi_1) * math.cos(phi_2) * math.sin(delta_lambda / 2) ** 2
    return radius_m * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def geodesic_distance(
    latitude_1: float, longitude_1: float, latitude_2: float, longitude_2: float, ellipsoid: Ellipsoid
) -> Distance:
    """Shortest distance on the ellipsoid (Vincenty's inverse formula).

    Parameters
    ----------
    latitude_1
        Latitude of the first point [degrees].
    longitude_1
        Longitude of the first point [degrees].
    latitude_2
        Latitude of the second point [degrees].
    longitude_2
        Longitude of the second point [degrees].
    ellipsoid
        The reference ellipsoid.

    Returns
    -------
    distance
        Distance [m] and the method. Within a millimetre of the exact geodesic where the iteration converges; for
        nearly antipodal points it does not, and the haversine distance on the mean sphere is returned instead.
    """
    a, f = ellipsoid.semi_major_m, ellipsoid.flattening
    b = ellipsoid.semi_minor_m
    u_1 = math.atan((1 - f) * math.tan(math.radians(latitude_1)))
    u_2 = math.atan((1 - f) * math.tan(math.radians(latitude_2)))
    sin_u1, cos_u1, sin_u2, cos_u2 = math.sin(u_1), math.cos(u_1), math.sin(u_2), math.cos(u_2)
    delta = math.radians(longitude_2 - longitude_1)
    lam = delta
    for _ in range(VINCENTY_MAX_ITERATIONS):
        sin_lam, cos_lam = math.sin(lam), math.cos(lam)
        sin_sigma = math.hypot(cos_u2 * sin_lam, cos_u1 * sin_u2 - sin_u1 * cos_u2 * cos_lam)
        if sin_sigma == 0:
            return Distance(0.0, "vincenty")
        cos_sigma = sin_u1 * sin_u2 + cos_u1 * cos_u2 * cos_lam
        sigma = math.atan2(sin_sigma, cos_sigma)
        sin_alpha = cos_u1 * cos_u2 * sin_lam / sin_sigma
        cos_alpha_squared = 1 - sin_alpha**2
        cos_2sigma_m = cos_sigma - 2 * sin_u1 * sin_u2 / cos_alpha_squared if cos_alpha_squared else 0.0
        c = f / 16 * cos_alpha_squared * (4 + f * (4 - 3 * cos_alpha_squared))
        previous = lam
        lam = delta + (1 - c) * f * sin_alpha * (
            sigma + c * sin_sigma * (cos_2sigma_m + c * cos_sigma * (-1 + 2 * cos_2sigma_m**2))
        )
        if abs(lam) > math.pi:
            break
        if abs(lam - previous) < VINCENTY_TOLERANCE:
            u_squared = cos_alpha_squared * (a**2 - b**2) / b**2
            big_a = 1 + u_squared / 16384 * (4096 + u_squared * (-768 + u_squared * (320 - 175 * u_squared)))
            big_b = u_squared / 1024 * (256 + u_squared * (-128 + u_squared * (74 - 47 * u_squared)))
            delta_sigma = (
                big_b
                * sin_sigma
                * (
                    cos_2sigma_m
                    + big_b
                    / 4
                    * (
                        cos_sigma * (-1 + 2 * cos_2sigma_m**2)
                        - big_b / 6 * cos_2sigma_m * (-3 + 4 * sin_sigma**2) * (-3 + 4 * cos_2sigma_m**2)
                    )
                )
            )
            return Distance(b * big_a * (sigma - delta_sigma), "vincenty")
    return Distance(haversine_distance(latitude_1, longitude_1, latitude_2, longitude_2), "haversine")
