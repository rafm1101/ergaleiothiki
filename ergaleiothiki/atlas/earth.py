import math

from ..perdix.coordinates import LocationGCS
from ._earth import EARTH_EQUATORIAL_RADIUS_KM
from ._earth import EARTH_MEAN_RADIUS_KM
from ._earth import EARTH_POLAR_RADIUS_KM
from ._earth import _compute_square_around_center


def compute_square_around_center(
    location: LocationGCS | dict,
    radius: float,
    equatorial_radius: float = EARTH_EQUATORIAL_RADIUS_KM,
    polar_radius: float = EARTH_POLAR_RADIUS_KM,
):
    location = LocationGCS(**location) if isinstance(location, dict) else location

    longitude_west, longitude_east, latitude_south, latitude_north = _compute_square_around_center(
        latitude=location.latitude,
        longitude=location.longitude,
        radius=radius,
        equatorial_radius=equatorial_radius,
        polar_radius=polar_radius,
    )
    return longitude_west, longitude_east, latitude_south, latitude_north


def compute_haversine_distance(
    location_1: LocationGCS | dict, location_2: LocationGCS | dict, radius: float = EARTH_MEAN_RADIUS_KM
) -> float:
    """
    Compute the great circle distance on the globe between two points specified in decimal degrees.
    Returned unit is the same as the unit of `radius` (default [km]).

    Parameters
    ---------
    location_1
        LocationGCS(latitude, longitude) or dictionary of the first location in decimal degrees.
    location_2
        LocationGCS(latitude, longitude) or dictionary of the second location in decimal degrees.
    radius
        Radius of the sphere. Defaults to the earth's mean radius [km].

    Returns
    -------
    distance
        Distance of the two points on the sphere in the unit of `radius`.
    """
    location_1 = LocationGCS(**location_1) if isinstance(location_1, dict) else location_1
    location_2 = LocationGCS(**location_2) if isinstance(location_2, dict) else location_2

    # Haversine minor_axis_length
    delta_latitude = location_2.latitude_radians - location_1.latitude_radians
    delta_longitude = location_2.longitude_radians - location_1.longitude_radians

    a = (
        math.sin(delta_latitude / 2) ** 2
        + math.cos(location_1.latitude_radians)
        * math.cos(location_2.latitude_radians)
        * math.sin(delta_longitude / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    distance = radius * c
    return distance
