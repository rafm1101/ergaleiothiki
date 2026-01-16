import abc
import dataclasses
import math

from ergaleiothiki.atlas._earth import _compute_square_around_center


class Coordinate(abc.ABC):
    @abc.abstractmethod
    def __str__(self):
        pass

    @abc.abstractmethod
    def to_string(self):
        pass


@dataclasses.dataclass(frozen=True)
class LocationGCS(Coordinate):
    latitude: float
    longitude: float

    def __str__(self):
        return f"GCS: ({self.latitude:.3f}N, {self.longitude:.3f}E)"

    def to_string(self):
        return f"Latitude: {self.latitude}, Longitude: {self.longitude}"

    @property
    def latitude_radians(self) -> float:
        """Convert latitude from degrees to radians."""
        return math.radians(self.latitude)

    @property
    def longitude_radians(self) -> float:
        """Convert longitude from degrees to radians."""
        return math.radians(self.longitude)


@dataclasses.dataclass(frozen=True)
class AreaGCS(Coordinate):
    north: float
    east: float
    south: float
    west: float

    def __str__(self):
        return f"GCS: ({self.north:.3f}N-{self.south:.3f}N, {self.west:.3f}E--{self.east:.3f}E)"

    def to_string(self):
        return f"Latitude: {self.north}N-{self.south}N, Longitude: {self.west}E--{self.east}E"


class AreaGCSFactory:
    @staticmethod
    def from_bounds(north: float, east: float, south: float, west: float) -> AreaGCS:
        return AreaGCS(north=north, east=east, south=south, west=west)

    @staticmethod
    def from_vertices(location_1: LocationGCS, location_2: LocationGCS) -> AreaGCS:
        return AreaGCS(
            north=max(location_1.latitude, location_2.latitude),
            east=max(location_1.longitude, location_2.longitude),
            south=min(location_1.latitude, location_2.latitude),
            west=min(location_1.longitude, location_2.longitude),
        )

    @staticmethod
    def from_center(location: LocationGCS, radius_km: float) -> AreaGCS:
        edges = _compute_square_around_center(
            latitude=location.latitude, longitude=location.longitude, radius=radius_km
        )
        return AreaGCS(north=edges[3], east=edges[1], south=edges[2], west=edges[0])
