"""Locations and rectangles in geographic (GCS) and projected (CCS) coordinates (ADR 0002, ADR 0003).

Every object carries the EPSG code of its CRS as the integer `crs`. Objects are immutable and validated when they are
created. Create them with keyword arguments: the order of coordinates differs between codes, the names do not.

Construction raises `ValueError` for a non-finite number, a latitude beyond 90 degrees, an inverted area (north below
south, west east of east) and a class that does not match the kind of a known code. Everything else that looks odd
is feedback: `check()` returns it and the same text is logged at INFO.
"""

import abc
import dataclasses
import logging
import math

from ergaleiothiki import crs as crs_table
from ergaleiothiki import geodesy

LOGGER = logging.getLogger(__name__)

DEFAULT_GCS = 4326
"""EPSG code of the geographic CRS that objects get if none is given."""
MAX_LATITUDE_DEG = 90.0
MAX_LONGITUDE_DEG = 180.0
EASTING_HALF_RANGE_M = 500_000.0
"""How far an easting may be from the central meridian of its zone before it is reported [m]."""
MAX_NORTHING_M = 10_000_000.0
M_PER_KM = 1000.0


def ellipsoid_of(crs: int, name: str | None = None) -> geodesy.Ellipsoid:
    """Find the ellipsoid of a CRS.

    Parameters
    ----------
    crs
        EPSG code.
    name
        Short form of an ellipsoid that overrides the table, for example `GRS80`.

    Returns
    -------
    ellipsoid
        The ellipsoid.

    Raises
    ------
    ValueError
        If the table does not know the ellipsoid of the code and none is given.
    """
    short_form = name or crs_table.describe(crs).ellipsoid
    if short_form is None:
        raise ValueError(
            f"The ellipsoid of EPSG:{crs} is unknown. Pass `ellipsoid=` (one of {sorted(geodesy.ELLIPSOIDS)})."
        )
    return geodesy.get_ellipsoid(short_form)


def _require_finite(**values: float) -> None:
    for name, value in values.items():
        if not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number, got {value!r}.")


def _require_kind(crs: int, kind: str, owner: str) -> None:
    info = crs_table.describe(crs)
    if info.kind is not None and info.kind != kind:
        raise ValueError(f"{owner} holds {kind} coordinates, but EPSG:{crs} is {info.kind}.")


def _require_latitude(**values: float) -> None:
    for name, value in values.items():
        if abs(value) > MAX_LATITUDE_DEG:
            raise ValueError(f"{name} must be within -90 and 90 degrees, got {value}.")


def _hemisphere(value: float, positive: str, negative: str) -> str:
    return f"{abs(value):.3f}{positive if value >= 0 else negative}"


def _log(owner: str, findings: tuple[str, ...]) -> None:
    for finding in findings:
        LOGGER.info("%s: %s", owner, finding)


def _longitude_findings(**values: float) -> list[str]:
    return [
        f"{name} {value} is outside -180 to 180 degrees."
        for name, value in values.items()
        if abs(value) > MAX_LONGITUDE_DEG
    ]


def _projected_findings(crs: int, northing: list[float], easting: list[float]) -> list[str]:
    info = crs_table.describe(crs)
    findings = []
    centre = info.central_easting
    if centre is not None:
        far_east = [value for value in easting if abs(value - centre) > EASTING_HALF_RANGE_M]
        if far_east:
            message = (
                f"easting {far_east[0]} is more than {EASTING_HALF_RANGE_M:g} m from the central meridian of "
                f"EPSG:{crs} (zone {info.zone})."
            )
            if all(abs(value - centre) <= EASTING_HALF_RANGE_M for value in northing):
                message += " Northing and easting may be swapped."
            findings.append(message)
    if info.family in ("UTM", "GK"):
        outside = [value for value in northing if not 0 <= value <= MAX_NORTHING_M]
        if outside:
            findings.append(f"northing {outside[0]} is outside 0 to {MAX_NORTHING_M:g} m.")
    return findings


def _axis_order(crs: int) -> str:
    axes = crs_table.describe(crs).axes
    if axes is None:
        raise ValueError(f"The axis order of EPSG:{crs} is unknown.")
    return axes


class Coordinate(abc.ABC):
    """Base of the coordinate objects."""

    crs: int

    @abc.abstractmethod
    def __str__(self) -> str:
        """Short text with the CRS and the values."""

    @abc.abstractmethod
    def to_string(self) -> str:
        """Longer text with named values.

        Returns
        -------
        text
            The values with their names.
        """

    @abc.abstractmethod
    def check(self) -> tuple[str, ...]:
        """Report what looks odd without being an error.

        Returns
        -------
        findings
            One sentence per finding; empty if nothing looks odd.
        """

    @property
    def crs_info(self) -> crs_table.CrsInfo:
        """What the table says about the CRS of this object."""
        return crs_table.describe(self.crs)


@dataclasses.dataclass(frozen=True)
class LocationGCS(Coordinate):
    """A point in geographic coordinates."""

    latitude: float
    """Degrees north."""
    longitude: float
    """Degrees east."""
    crs: int = DEFAULT_GCS
    """EPSG code of a geographic CRS."""

    def __post_init__(self) -> None:
        """Verify inputs."""
        _require_finite(latitude=self.latitude, longitude=self.longitude)
        _require_latitude(latitude=self.latitude)
        _require_kind(self.crs, crs_table.KIND_GEOGRAPHIC, "LocationGCS")
        _log(str(self), self.check())

    def __str__(self) -> str:
        """Represent datum."""
        return f"GCS({self.crs}): ({_hemisphere(self.latitude, 'N', 'S')}, {_hemisphere(self.longitude, 'E', 'W')})"

    def to_string(self) -> str:
        """Convert datum to string."""
        return f"Latitude: {self.latitude}, Longitude: {self.longitude}"

    def check(self) -> tuple[str, ...]:
        """Verify order."""
        return tuple(_longitude_findings(longitude=self.longitude))

    @property
    def latitude_radians(self) -> float:
        """Latitude in radians."""
        return math.radians(self.latitude)

    @property
    def longitude_radians(self) -> float:
        """Longitude in radians."""
        return math.radians(self.longitude)

    def in_axis_order(self) -> tuple[float, float]:
        """Give the coordinates in the order that the CRS defines.

        Returns
        -------
        values
            `(latitude, longitude)` for the geographic codes of the table.

        Raises
        ------
        ValueError
            If the table does not know the axis order of the code.
        """
        _axis_order(self.crs)
        return self.latitude, self.longitude

    @property
    def __geo_interface__(self) -> dict:
        """GeoJSON-like point, `x` is the longitude and `y` the latitude."""
        return {"type": "Point", "coordinates": (self.longitude, self.latitude)}


@dataclasses.dataclass(frozen=True)
class AreaGCS(Coordinate):
    """A rectangle in geographic coordinates, bounded by meridians and parallels."""

    north: float
    east: float
    south: float
    west: float
    crs: int = DEFAULT_GCS
    """EPSG code of a geographic CRS."""

    def __post_init__(self) -> None:
        """Verify inputs."""
        _require_finite(north=self.north, east=self.east, south=self.south, west=self.west)
        _require_latitude(north=self.north, south=self.south)
        if self.north < self.south:
            raise ValueError(f"north ({self.north}) must not be below south ({self.south}).")
        if self.west > self.east:
            raise ValueError(f"west ({self.west}) must not be east of east ({self.east}).")
        _require_kind(self.crs, crs_table.KIND_GEOGRAPHIC, "AreaGCS")
        _log(str(self), self.check())

    def __str__(self) -> str:
        """Represent datum."""
        return (
            f"GCS({self.crs}): ({_hemisphere(self.north, 'N', 'S')}-{_hemisphere(self.south, 'N', 'S')}, "
            f"{_hemisphere(self.west, 'E', 'W')}--{_hemisphere(self.east, 'E', 'W')})"
        )

    def to_string(self) -> str:
        """Convert datum to string."""
        return f"Latitude: {self.north}N-{self.south}N, Longitude: {self.west}E--{self.east}E"

    def check(self) -> tuple[str, ...]:
        """Verify order."""
        return tuple(_longitude_findings(west=self.west, east=self.east))

    @property
    def bounds(self) -> tuple[float, float, float, float]:
        """`(west, south, east, north)`, the order of shapely and geopandas."""
        return self.west, self.south, self.east, self.north

    @property
    def __geo_interface__(self) -> dict:
        """GeoJSON-like polygon with `x` as longitude and `y` as latitude."""
        return _polygon(self)


def _polygon(area: "AreaGCS | AreaCCS") -> dict:
    west, south, east, north = area.bounds
    ring = ((west, south), (east, south), (east, north), (west, north), (west, south))
    return {"type": "Polygon", "coordinates": (ring,)}


class AreaGCSFactory:
    """Factory of rectangles in geographic coordinates."""

    @staticmethod
    def from_bounds(north: float, east: float, south: float, west: float, crs: int = DEFAULT_GCS) -> AreaGCS:
        """Generate from the four edges.

        Parameters
        ----------
        north
            Northern edge [degrees].
        east
            Eastern edge [degrees].
        south
            Southern edge [degrees].
        west
            Western edge [degrees].
        crs
            EPSG code.

        Returns
        -------
        area
            The rectangle.
        """
        return AreaGCS(north=north, east=east, south=south, west=west, crs=crs)

    @staticmethod
    def from_vertices(location_1: LocationGCS, location_2: LocationGCS) -> AreaGCS:
        """Generate from any pair of opposing vertices.

        Parameters
        ----------
        location_1
            One corner.
        location_2
            The opposite corner.

        Returns
        -------
        area
            The rectangle.

        Raises
        ------
        ValueError
            If the two locations have different CRSs.
        """
        if location_1.crs != location_2.crs:
            raise ValueError(f"The locations have different CRSs: EPSG:{location_1.crs} and EPSG:{location_2.crs}.")
        return AreaGCS(
            north=max(location_1.latitude, location_2.latitude),
            east=max(location_1.longitude, location_2.longitude),
            south=min(location_1.latitude, location_2.latitude),
            west=min(location_1.longitude, location_2.longitude),
            crs=location_1.crs,
        )

    @staticmethod
    def from_center(location: LocationGCS, radius_km: float, ellipsoid: str | None = None) -> AreaGCS:
        """Generate from the center location and an extent [km] in each direction (ADR 0003).

        Parameters
        ----------
        location
            Center of the box.
        radius_km
            Half the side of the box [km], measured along the meridian and along the parallel of the center.
        ellipsoid
            Short form of the ellipsoid; the one of the CRS by default.

        Returns
        -------
        area
            The rectangle.
        """
        return AreaGCSFactory.from_boxlength(location, radius_km * 2, radius_km * 2, ellipsoid)

    @staticmethod
    def from_boxlength(
        location: LocationGCS, meridional_km: float, zonal_km: float, ellipsoid: str | None = None
    ) -> AreaGCS:
        """Generate from the center location and the meridional (N-S) and zonal (E-W) extent [km].

        Parameters
        ----------
        location
            Center of the box.
        meridional_km
            North-south extent [km], along the meridian of the center.
        zonal_km
            East-west extent [km], along the parallel of the center.
        ellipsoid
            Short form of the ellipsoid; the one of the CRS by default.

        Returns
        -------
        area
            The rectangle.
        """
        edges = geodesy.box_edges(
            latitude=location.latitude,
            longitude=location.longitude,
            half_meridional_m=meridional_km * M_PER_KM / 2,
            half_zonal_m=zonal_km * M_PER_KM / 2,
            ellipsoid=ellipsoid_of(location.crs, ellipsoid),
        )
        return AreaGCS(north=edges.north, east=edges.east, south=edges.south, west=edges.west, crs=location.crs)


@dataclasses.dataclass(frozen=True)
class LocationCCS(Coordinate):
    """A point in projected coordinates [m]."""

    northing: float
    easting: float
    crs: int
    """EPSG code of a projected CRS. There is no default."""

    def __post_init__(self) -> None:
        """Verify inputs."""
        _require_finite(northing=self.northing, easting=self.easting)
        _require_kind(self.crs, crs_table.KIND_PROJECTED, "LocationCCS")
        _log(str(self), self.check())

    def __str__(self) -> str:
        """Represent datum."""
        return f"CCS({self.crs}): ({self.northing:.3f}N, {self.easting:.3f}E)"

    def to_string(self) -> str:
        """Convert datum to string."""
        return f"[{self.crs}] Northing: {self.northing}, Easting: {self.easting}"

    def check(self) -> tuple[str, ...]:
        """Verify order."""
        return tuple(_projected_findings(self.crs, [self.northing], [self.easting]))

    @property
    def zone(self) -> int | None:
        """Zone number for UTM and Gauss-Krueger codes of the table, else `None`."""
        return self.crs_info.zone

    def in_axis_order(self) -> tuple[float, float]:
        """Give the coordinates in the order that the CRS defines.

        Returns
        -------
        values
            `(easting, northing)` for `e,n` codes and `(northing, easting)` for `n,e` codes.

        Raises
        ------
        ValueError
            If the table does not know the axis order of the code.
        """
        if _axis_order(self.crs) == "n,e":
            return self.northing, self.easting
        return self.easting, self.northing

    @property
    def __geo_interface__(self) -> dict:
        """GeoJSON-like point, `x` is the easting and `y` the northing."""
        return {"type": "Point", "coordinates": (self.easting, self.northing)}


@dataclasses.dataclass(frozen=True)
class AreaCCS(Coordinate):
    """A rectangle in projected coordinates [m]."""

    north: float
    east: float
    south: float
    west: float
    crs: int
    """EPSG code of a projected CRS. There is no default."""

    def __post_init__(self) -> None:
        """Verify inputs."""
        _require_finite(north=self.north, east=self.east, south=self.south, west=self.west)
        if self.north < self.south:
            raise ValueError(f"north ({self.north}) must not be below south ({self.south}).")
        if self.west > self.east:
            raise ValueError(f"west ({self.west}) must not be east of east ({self.east}).")
        _require_kind(self.crs, crs_table.KIND_PROJECTED, "AreaCCS")
        _log(str(self), self.check())

    def __str__(self) -> str:
        """Represent datum."""
        return f"CCS({self.crs}): ({self.north:.3f}-{self.south:.3f}, {self.west:.3f}--{self.east:.3f})"

    def to_string(self) -> str:
        """Convert datum to string."""
        return f"[{self.crs}] Northing: {self.north}-{self.south}, Easting: {self.west}--{self.east}"

    def check(self) -> tuple[str, ...]:
        """Verify order."""
        return tuple(_projected_findings(self.crs, [self.north, self.south], [self.east, self.west]))

    @property
    def zone(self) -> int | None:
        """Zone number for UTM and Gauss-Krueger codes of the table, else `None`."""
        return self.crs_info.zone

    @property
    def bounds(self) -> tuple[float, float, float, float]:
        """`(west, south, east, north)`, the order of shapely and geopandas."""
        return self.west, self.south, self.east, self.north

    @property
    def __geo_interface__(self) -> dict:
        """GeoJSON-like polygon with `x` as easting and `y` as northing."""
        return _polygon(self)


class AreaCCSFactory:
    """Factory of rectangles in projected coordinates."""

    @staticmethod
    def from_bounds(north: float, east: float, south: float, west: float, crs: int) -> AreaCCS:
        """Generate from the four edges.

        Parameters
        ----------
        north
            Northern edge [m].
        east
            Eastern edge [m].
        south
            Southern edge [m].
        west
            Western edge [m].
        crs
            EPSG code.

        Returns
        -------
        area
            The rectangle.
        """
        return AreaCCS(north=north, east=east, south=south, west=west, crs=crs)

    @staticmethod
    def from_vertices(location_1: LocationCCS, location_2: LocationCCS) -> AreaCCS:
        """Generate from any pair of opposing vertices.

        Parameters
        ----------
        location_1
            One corner.
        location_2
            The opposite corner.

        Returns
        -------
        area
            The rectangle.

        Raises
        ------
        ValueError
            If the two locations have different CRSs.
        """
        if location_1.crs != location_2.crs:
            raise ValueError(
                "Generating AreaCCS from two locations. Expect their coordinates in the same CRS, "
                f"but are EPSG:{location_1.crs} and EPSG:{location_2.crs}"
            )
        return AreaCCS(
            north=max(location_1.northing, location_2.northing),
            east=max(location_1.easting, location_2.easting),
            south=min(location_1.northing, location_2.northing),
            west=min(location_1.easting, location_2.easting),
            crs=location_1.crs,
        )

    @staticmethod
    def from_center(location: LocationCCS, radius_km: float) -> AreaCCS:
        """Generate from the center location and an extent [km] in each direction.

        Parameters
        ----------
        location
            Center of the box.
        radius_km
            Half the side of the box [km].

        Returns
        -------
        area
            The rectangle.
        """
        return AreaCCSFactory.from_boxlength(location, radius_km * 2, radius_km * 2)

    @staticmethod
    def from_boxlength(location: LocationCCS, meridional_km: float, zonal_km: float) -> AreaCCS:
        """Generate from the center location and the meridional (N-S) and zonal (E-W) extent [km].

        Parameters
        ----------
        location
            Center of the box.
        meridional_km
            North-south extent [km].
        zonal_km
            East-west extent [km].

        Returns
        -------
        area
            The rectangle.
        """
        half_meridional_m = meridional_km * M_PER_KM / 2
        half_zonal_m = zonal_km * M_PER_KM / 2
        return AreaCCS(
            north=location.northing + half_meridional_m,
            east=location.easting + half_zonal_m,
            south=location.northing - half_meridional_m,
            west=location.easting - half_zonal_m,
            crs=location.crs,
        )
