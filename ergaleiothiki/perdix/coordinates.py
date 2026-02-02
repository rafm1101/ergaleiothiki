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
    """Basic object holding GCS coordinates."""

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
    """Basic object holding rectangles in GCS coordinates."""

    north: float
    east: float
    south: float
    west: float

    def __str__(self):
        return f"GCS: ({self.north:.3f}N-{self.south:.3f}N, {self.west:.3f}E--{self.east:.3f}E)"

    def to_string(self):
        return f"Latitude: {self.north}N-{self.south}N, Longitude: {self.west}E--{self.east}E"


class AreaGCSFactory:
    """Factory of rectangles in GCS coordinates."""

    @staticmethod
    def from_bounds(north: float, east: float, south: float, west: float) -> AreaGCS:
        return AreaGCS(north=north, east=east, south=south, west=west)

    @staticmethod
    def from_vertices(location_1: LocationGCS, location_2: LocationGCS) -> AreaGCS:
        """Generate from any pair of opposing vertices."""
        return AreaGCS(
            north=max(location_1.latitude, location_2.latitude),
            east=max(location_1.longitude, location_2.longitude),
            south=min(location_1.latitude, location_2.latitude),
            west=min(location_1.longitude, location_2.longitude),
        )

    @staticmethod
    def from_center(location: LocationGCS, radius_km: float) -> AreaGCS:
        """Generate from the center location and any extend [km] in each direction."""
        edges = _compute_square_around_center(
            latitude=location.latitude, longitude=location.longitude, radius=radius_km
        )
        return AreaGCS(north=edges[3], east=edges[1], south=edges[2], west=edges[0])

    @staticmethod
    def from_boxlength(location: LocationGCS, meridional_km: float, zonal_km: float) -> AreaGCS:
        """Generate from the center location and meridional (N-S) and zonal (E-W) extend [km]."""
        edges_meridional = _compute_square_around_center(
            latitude=location.latitude, longitude=location.longitude, radius=meridional_km / 2
        )
        edges_zonal = _compute_square_around_center(
            latitude=location.latitude, longitude=location.longitude, radius=zonal_km / 2
        )
        return AreaGCS(north=edges_meridional[3], east=edges_zonal[1], south=edges_meridional[2], west=edges_zonal[0])


@dataclasses.dataclass(frozen=True)
class LocationCCS(Coordinate):
    """Basic object holding CCS coordinates."""

    northing: float
    easting: float
    zone: int

    def __str__(self):
        return f"CCS({self.zone}): ({self.northing:.3f}N, {self.easting:.3f}E)"

    def to_string(self):
        return f"[{self.zone}] Northing: {self.northing}, Longitude: {self.easting}"


@dataclasses.dataclass(frozen=True)
class AreaCCS(Coordinate):
    """Basic object holding rectangles in CCS coordinates."""

    north: float
    east: float
    south: float
    west: float
    zone: int

    def __str__(self):
        return f"CCS({self.zone}): ({self.north:.3f}-{self.south:.3f}, {self.west:.3f}--{self.east:.3f})"

    def to_string(self):
        return f"[{self.zone}] Northing: {self.north}-{self.south}, Easting: {self.west}--{self.east}"


class AreaCCSFactory:
    """Factory of rectangles in CCS coordinates."""

    @staticmethod
    def from_bounds(north: float, east: float, south: float, west: float, zone: int) -> AreaCCS:
        return AreaCCS(north=north, east=east, south=south, west=west, zone=zone)

    @staticmethod
    def from_vertices(location_1: LocationCCS, location_2: LocationCCS) -> AreaCCS:
        """Generate from any pair of opposing vertices."""
        if location_1.zone != location_2.zone:
            raise ValueError(
                "Generating AreaCCS from two locations. Expect their coordiantes in the same zone, "
                f"but are {location_1.zone} and {location_2.zone}"
            )
        return AreaCCS(
            north=max(location_1.northing, location_2.northing),
            east=max(location_1.easting, location_2.easting),
            south=min(location_1.northing, location_2.northing),
            west=min(location_1.easting, location_2.easting),
            zone=location_1.zone,
        )

    @staticmethod
    def from_center(location: LocationCCS, radius_km: float) -> AreaCCS:
        """Generate from the center location and any extend [km] in each direction."""
        radius_m = radius_km * 1000
        return AreaCCS(
            north=location.northing + radius_m,
            east=location.easting + radius_m,
            south=location.northing - radius_m,
            west=location.easting - radius_m,
            zone=location.zone,
        )

    @staticmethod
    def from_boxlength(location: LocationCCS, meridional_km: float, zonal_km: float) -> AreaCCS:
        """Generate from the center location and meridional (N-S) and zonal (E-W) extend [km]."""
        half_meridional_m = meridional_km * 1000 / 2
        half_zonal_m = zonal_km * 1000 / 2
        return AreaCCS(
            north=location.northing + half_meridional_m,
            east=location.easting + half_zonal_m,
            south=location.northing - half_meridional_m,
            west=location.easting - half_zonal_m,
            zone=location.zone,
        )
