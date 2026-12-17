import math

import pytest

from ergaleiothiki.geodesy import (
    ELLIPSOIDS,
    box_edges,
    geodesic_distance,
    get_ellipsoid,
    haversine_distance,
    latitude_offset,
    longitude_offset,
    meridional_radius,
    prime_vertical_radius,
)

WGS84 = ELLIPSOIDS["WGS84"]
LATITUDES = range(0, 81, 10)
SIZES_M = (100.0, 1_000.0, 10_000.0, 50_000.0, 100_000.0, 200_000.0)
BOX_TOLERANCE_M = 1.0


def test_ellipsoid_constants():
    assert WGS84.semi_minor_m == pytest.approx(6356752.314245, abs=1e-5)
    assert ELLIPSOIDS["GRS80"].semi_minor_m == pytest.approx(6356752.314140, abs=1e-5)
    assert set(ELLIPSOIDS) == {"WGS84", "GRS80", "WGS72", "Bessel1841"}


def test_an_unknown_ellipsoid_is_refused_with_the_known_names():
    with pytest.raises(ValueError, match="Bessel1841"):
        get_ellipsoid("Clarke1866")


def test_radii_of_curvature():
    assert meridional_radius(0, WGS84) == pytest.approx(6335439.327, abs=1e-3)
    assert prime_vertical_radius(0, WGS84) == pytest.approx(6378137.0)
    assert meridional_radius(90, WGS84) == pytest.approx(prime_vertical_radius(90, WGS84))


def test_zero_distance_gives_zero_offset():
    assert latitude_offset(50, 0, WGS84) == 0
    assert longitude_offset(50, 0, WGS84) == 0


def test_a_negative_distance_goes_the_other_way():
    assert latitude_offset(50, -1000, WGS84) == pytest.approx(-latitude_offset(50, 1000, WGS84), rel=1e-4)


def test_a_parallel_at_the_pole_has_no_length():
    with pytest.raises(ValueError, match="no length"):
        longitude_offset(90, 1000, WGS84)


def test_the_box_is_symmetric_around_its_centre():
    edges = box_edges(52.0, 13.0, 10_000, 10_000, WGS84)
    assert edges.east - 13.0 == pytest.approx(13.0 - edges.west)
    assert edges.north - 52.0 == pytest.approx(52.0 - edges.south, rel=1e-4)


@pytest.mark.parametrize("latitude", LATITUDES)
@pytest.mark.parametrize("size_m", SIZES_M)
def test_the_north_edge_is_within_the_tolerance_of_the_geodesic(latitude, size_m):
    pyproj = pytest.importorskip("pyproj")
    geod = pyproj.Geod(a=WGS84.semi_major_m, f=WGS84.flattening)
    _, true_latitude, _ = geod.fwd(0, latitude, 0, size_m)
    edges = box_edges(latitude, 0.0, size_m, size_m, WGS84)
    error = geod.inv(0, edges.north, 0, true_latitude)[2]
    assert error < BOX_TOLERANCE_M


@pytest.mark.parametrize("latitude", LATITUDES)
@pytest.mark.parametrize("size_m", SIZES_M)
def test_the_east_edge_is_a_parallel_arc_of_the_stated_length(latitude, size_m):
    edges = box_edges(latitude, 0.0, size_m, size_m, WGS84)
    arc = math.radians(edges.east) * prime_vertical_radius(latitude, WGS84) * math.cos(math.radians(latitude))
    assert arc == pytest.approx(size_m, abs=BOX_TOLERANCE_M)


def test_haversine_known_values():
    assert haversine_distance(0, 0, 1, 0) == pytest.approx(111195.08, abs=0.01)
    assert haversine_distance(52.5, 13.4, 48.85, 2.35) == pytest.approx(876_800, abs=100)


def test_geodesic_distance_of_the_same_point_is_zero():
    assert geodesic_distance(10, 10, 10, 10, WGS84) == (0.0, "vincenty")


def test_geodesic_distance_known_value():
    """Flinders Peak to Buninyong, the example of Vincenty (1975): 54972.271 m on the GRS80 ellipsoid class."""
    distance = geodesic_distance(
        -(37 + 57 / 60 + 3.72030 / 3600),
        144 + 25 / 60 + 29.52440 / 3600,
        -(37 + 39 / 60 + 10.15610 / 3600),
        143 + 55 / 60 + 35.38390 / 3600,
        ELLIPSOIDS["GRS80"],
    )
    assert distance.method == "vincenty"
    assert distance.metres == pytest.approx(54972.271, abs=0.001)


def test_geodesic_distance_along_the_equator_and_a_meridian():
    assert geodesic_distance(0, 0, 0, 1, WGS84).metres == pytest.approx(WGS84.semi_major_m * math.radians(1), abs=1e-6)
    assert geodesic_distance(0, 0, 1, 0, WGS84).metres == pytest.approx(110574.389, abs=0.001)


def test_nearly_antipodal_points_fall_back_to_the_sphere_and_say_so():
    distance = geodesic_distance(0, 0, 0.5, 179.7, WGS84)
    assert distance.method == "haversine"
    assert distance.metres == pytest.approx(19_950_000, rel=0.01)


@pytest.mark.parametrize(
    ("latitude_1", "longitude_1", "latitude_2", "longitude_2"),
    [(52.0, 13.0, 48.0, 2.0), (-33.0, 151.0, 35.0, 139.0), (80.0, 0.0, 80.0, 90.0), (0.0, 0.0, 10.0, 170.0)],
)
def test_geodesic_distance_matches_pyproj_within_a_millimetre(latitude_1, longitude_1, latitude_2, longitude_2):
    pyproj = pytest.importorskip("pyproj")
    geod = pyproj.Geod(a=WGS84.semi_major_m, f=WGS84.flattening)
    expected = geod.inv(longitude_1, latitude_1, longitude_2, latitude_2)[2]
    distance = geodesic_distance(latitude_1, longitude_1, latitude_2, longitude_2, WGS84)
    assert distance.method == "vincenty"
    assert distance.metres == pytest.approx(expected, abs=1e-3)
