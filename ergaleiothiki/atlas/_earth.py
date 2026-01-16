import math

# Radii in [km] according to World Geodetic System (WGS) current version WSG84.
EARTH_EQUATORIAL_RADIUS_KM = 6378.137
EARTH_POLAR_RADIUS_KM = 6356.7523
EARTH_MEAN_RADIUS_KM = 6371.0088


def _compute_square_around_center(
    latitude: float,
    longitude: float,
    radius: float,
    equatorial_radius: float = EARTH_EQUATORIAL_RADIUS_KM,
    polar_radius: float = EARTH_POLAR_RADIUS_KM,
):

    radius_at_latitude = _compute_geocentric_radius(
        latitude, equatorial_radius=equatorial_radius, polar_radius=polar_radius
    ) * math.cos(math.radians(latitude))

    longitude_west = longitude - _convert_length_of_arc_to_degrees(radius, radius_at_latitude)
    longitude_east = longitude + _convert_length_of_arc_to_degrees(radius, radius_at_latitude)

    latitude_south = latitude - _convert_length_of_arc_to_degrees(radius, polar_radius)
    latitude_north = latitude + _convert_length_of_arc_to_degrees(radius, polar_radius)
    return longitude_west, longitude_east, latitude_south, latitude_north


def _convert_length_of_arc_to_degrees(arc_length: float, radius: float) -> float:
    """Convert the length of an arc to the angle it covers. Require `distance` and `radius` to be of same unit."""
    circumference = radius * 2 * math.pi
    degrees = arc_length / circumference * 360
    return degrees


def _compute_geocentric_radius(
    latitude, equatorial_radius=EARTH_EQUATORIAL_RADIUS_KM, polar_radius=EARTH_POLAR_RADIUS_KM
):
    """
    Return the geocentric radius at the given latitude.

    Notes
    -----
    1. See https://en.wikipedia.org/wiki/Earth_radius for reference.
    2. Ensure `equatorial_radius` and `polar_radius` are of the same unit, `radius` will be exactly that one.
    """

    latitude = math.radians(latitude)

    c = (equatorial_radius**2 * math.cos(latitude)) ** 2
    d = (polar_radius**2 * math.sin(latitude)) ** 2
    e = (equatorial_radius * math.cos(latitude)) ** 2
    f = (polar_radius * math.sin(latitude)) ** 2
    radius = math.sqrt((c + d) / (e + f))
    return radius
