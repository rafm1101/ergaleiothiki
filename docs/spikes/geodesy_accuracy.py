"""Measure how far the current box and distance functions are from the ellipsoidal truth (pyproj.Geod).

Run: python docs/spikes/geodesy_accuracy.py
Needs pyproj (development only). Prints worst-case errors over latitudes 0 to 80 degrees and sizes 100 m to 200 km.

Box: the half side `d` is measured from the centre to the north edge along the meridian and to the east edge along the
parallel. Truth for the north edge: the point at distance d on azimuth 0. Truth for the east edge: the longitude of the
point reached from the centre by the geodesic of length d on azimuth 90, compared with the parallel-arc formula.
East edge: in this script the truth is the parallel arc of length d, so the curvature and midpoint boxes are exact by
construction; the current code is measured against the same definition.
Distance: haversine on the mean sphere against the geodesic.
"""

import math

from pyproj import Geod

A, F = 6378137.0, 1 / 298.257223563
E2 = F * (2 - F)
GEOD = Geod(a=A, f=F)
SIZES_M = (100.0, 1_000.0, 10_000.0, 50_000.0, 100_000.0, 200_000.0)
LATITUDES = range(0, 81, 10)
MEAN_RADIUS_M = 6371008.8
POLAR_RADIUS_M = 6356752.3


def current_box(lat: float, d: float) -> tuple[float, float]:
    """Half-extent in degrees (north, east) as the current code computes it (WGS 84 radii, geocentric radius)."""
    phi = math.radians(lat)
    a, b = A, POLAR_RADIUS_M
    num = (a * a * math.cos(phi)) ** 2 + (b * b * math.sin(phi)) ** 2
    den = (a * math.cos(phi)) ** 2 + (b * math.sin(phi)) ** 2
    geocentric = math.sqrt(num / den)
    to_deg = lambda arc, radius: arc / (2 * math.pi * radius) * 360  # noqa: E731
    return to_deg(d, b), to_deg(d, geocentric * math.cos(phi))


def curvature_box(lat: float, d: float) -> tuple[float, float]:
    """Half-extent in degrees (north, east) with the radii of curvature at the centre latitude."""
    phi = math.radians(lat)
    w = math.sqrt(1 - E2 * math.sin(phi) ** 2)
    meridional = A * (1 - E2) / w**3
    prime_vertical = A / w
    return math.degrees(d / meridional), math.degrees(d / (prime_vertical * math.cos(phi)))


def midpoint_box(lat: float, d: float) -> tuple[float, float]:
    """Half-extent in degrees (north, east): the meridional radius is taken at the middle of the arc (iterated)."""
    d_north, d_east = curvature_box(lat, d)
    for _ in range(3):
        phi = math.radians(lat + d_north / 2)
        meridional = A * (1 - E2) / (1 - E2 * math.sin(phi) ** 2) ** 1.5
        d_north = math.degrees(d / meridional)
    return d_north, d_east


def worst_box_errors(box) -> tuple[float, float]:
    """Worst error in metres of the north edge (against the geodesic) and the east edge (against the parallel arc)."""
    worst_north = worst_east = 0.0
    for lat in LATITUDES:
        phi = math.radians(lat)
        for d in SIZES_M:
            d_north, d_east = box(lat, d)
            _, true_lat, _ = GEOD.fwd(0, lat, 0, d)
            worst_north = max(worst_north, GEOD.inv(0, lat + d_north, 0, true_lat)[2])
            arc = math.radians(d_east) * A / math.sqrt(1 - E2 * math.sin(phi) ** 2) * math.cos(phi)
            worst_east = max(worst_east, abs(arc - d))
    return worst_north, worst_east


def worst_haversine_error() -> tuple[float, float]:
    """Worst absolute (m) and relative error of the haversine distance on the mean sphere."""
    absolute = relative = 0.0
    for lat in LATITUDES:
        for d in SIZES_M:
            for azimuth in (0, 45, 90):
                lon2, lat2, _ = GEOD.fwd(0, lat, azimuth, d)
                p1, p2 = math.radians(lat), math.radians(lat2)
                a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2) / 2) ** 2
                haversine = 2 * MEAN_RADIUS_M * math.asin(math.sqrt(a))
                absolute = max(absolute, abs(haversine - d))
                relative = max(relative, abs(haversine - d) / d)
    return absolute, relative


if __name__ == "__main__":
    for name, box in (("current", current_box), ("curvature", curvature_box), ("midpoint", midpoint_box)):
        north, east = worst_box_errors(box)
        print(f"box {name:9}: worst north edge {north:10.3f} m, worst east edge {east:10.3f} m")
    absolute, relative = worst_haversine_error()
    print(f"haversine    : worst {absolute:10.1f} m, worst relative {relative:.4%}")
