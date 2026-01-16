import dataclasses

import pytest

from ergaleiothiki.perdix.coordinates import AreaGCS
from ergaleiothiki.perdix.coordinates import AreaGCSFactory
from ergaleiothiki.perdix.coordinates import LocationGCS


@pytest.fixture
def location_gcs_potsdam():
    return LocationGCS(latitude=52.4, longitude=13.07)


def test_location_gcs_is_immutable(location_gcs_potsdam):
    with pytest.raises(dataclasses.FrozenInstanceError):
        location_gcs_potsdam.longitude = 23


def test_location_gcs_coverts_radians(location_gcs_potsdam):
    assert location_gcs_potsdam.latitude_radians == pytest.approx(0.91455, abs=1e-5)
    assert location_gcs_potsdam.longitude_radians == pytest.approx(0.22811, abs=1e-5)


def test_area_gcs_is_immutable():
    area = AreaGCS(north=53, east=12, south=52, west=10)
    with pytest.raises(dataclasses.FrozenInstanceError):
        area.longitude = 23


def test_area_gcs_preserves_geometry():
    area = AreaGCS(north=53, east=12, south=52, west=10)
    assert area.north > area.south
    assert area.east > area.west


def test_area_gcs_factory_from_bounds():
    area = AreaGCSFactory.from_bounds(north=53, east=12, south=52, west=10)
    assert area.north == 53
    assert area.east == 12
    assert area.south == 52
    assert area.west == 10


@pytest.mark.parametrize(
    "latitude_1, latitude_2, longitude_1, longitude_2",
    [(53, 52, 12, 10), (53, 52, 10, 12), (52, 53, 10, 12)],
)
def test_area_gcs_factory_from_vertices_orders_correctly(latitude_1, latitude_2, longitude_1, longitude_2):
    location_1 = LocationGCS(latitude=latitude_1, longitude=longitude_1)
    location_2 = LocationGCS(latitude=latitude_2, longitude=longitude_2)
    area = AreaGCSFactory.from_vertices(location_1, location_2)
    assert area.north == max(latitude_1, latitude_2)
    assert area.east == max(longitude_1, longitude_2)
    assert area.south == min(latitude_1, latitude_2)
    assert area.west == min(longitude_1, longitude_2)


def test_area_gcs_factory_from_center_preserves_properties(location_gcs_potsdam):
    area = AreaGCSFactory.from_center(location=location_gcs_potsdam, radius_km=1.0)
    assert area.south < location_gcs_potsdam.latitude < area.north
    assert area.west < location_gcs_potsdam.longitude < area.east
    assert area.north - location_gcs_potsdam.latitude == pytest.approx(location_gcs_potsdam.latitude - area.south)
    assert area.east - location_gcs_potsdam.longitude == pytest.approx(location_gcs_potsdam.longitude - area.west)
