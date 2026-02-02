import dataclasses

import pytest

from ergaleiothiki.perdix.coordinates import AreaCCS
from ergaleiothiki.perdix.coordinates import AreaCCSFactory
from ergaleiothiki.perdix.coordinates import AreaGCS
from ergaleiothiki.perdix.coordinates import AreaGCSFactory
from ergaleiothiki.perdix.coordinates import LocationCCS
from ergaleiothiki.perdix.coordinates import LocationGCS


@pytest.fixture
def location_gcs_potsdam():
    return LocationGCS(latitude=52.4, longitude=13.07)


@pytest.fixture
def location_ccs_potsdam():
    return LocationCCS(northing=5807232, easting=367917, zone=33)


def test_location_gcs_is_immutable(location_gcs_potsdam):
    with pytest.raises(dataclasses.FrozenInstanceError):
        location_gcs_potsdam.longitude = 23


def test_location_gcs_coverts_radians(location_gcs_potsdam):
    assert location_gcs_potsdam.latitude_radians == pytest.approx(0.91455, abs=1e-5)
    assert location_gcs_potsdam.longitude_radians == pytest.approx(0.22811, abs=1e-5)


def test_area_gcs_is_immutable():
    area = AreaGCS(north=53, east=12, south=52, west=10)
    with pytest.raises(dataclasses.FrozenInstanceError):
        area.north = 23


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


def test_area_gcs_factory_from_boxlength_preserves_properties(location_gcs_potsdam):
    area = AreaGCSFactory.from_boxlength(location=location_gcs_potsdam, meridional_km=1.11, zonal_km=2.1)
    assert area.south < location_gcs_potsdam.latitude < area.north
    assert area.west < location_gcs_potsdam.longitude < area.east
    assert area.north - location_gcs_potsdam.latitude == pytest.approx(location_gcs_potsdam.latitude - area.south)
    assert area.east - location_gcs_potsdam.longitude == pytest.approx(location_gcs_potsdam.longitude - area.west)
    assert area.north - area.south == pytest.approx(0.01, abs=1e-5)
    assert area.east - area.west == pytest.approx(0.031, abs=2e-5)


def test_location_ccs_is_immutable(location_ccs_potsdam):
    with pytest.raises(dataclasses.FrozenInstanceError):
        location_ccs_potsdam.northing = 5800000


def test_area_ccs_is_immutable():
    area = AreaCCS(north=5808000, east=369000, south=5807000, west=367000, zone=33)
    with pytest.raises(dataclasses.FrozenInstanceError):
        area.north = 23


def test_area_ccs_preserves_geometry():
    area = AreaCCS(north=5808000, east=369000, south=5807000, west=367000, zone=33)
    assert area.north > area.south
    assert area.east > area.west


def test_area_ccs_factory_from_bounds():
    area = AreaCCSFactory.from_bounds(north=5808000, east=369000, south=5807000, west=367000, zone=33)
    assert area.north == 5808000
    assert area.east == 369000
    assert area.south == 5807000
    assert area.west == 367000
    assert area.zone == 33


@pytest.mark.parametrize(
    "northing_1, northing_2, easting_1, easting_2",
    [(5808000, 5807000, 369000, 367000), (5808000, 5807000, 367000, 369000), (5807000, 5808000, 367000, 369000)],
)
def test_area_ccs_factory_from_vertices_orders_correctly(northing_1, northing_2, easting_1, easting_2):
    location_1 = LocationCCS(northing=northing_1, easting=easting_1, zone=33)
    location_2 = LocationCCS(northing=northing_2, easting=easting_2, zone=33)
    area = AreaCCSFactory.from_vertices(location_1, location_2)
    assert area.north == max(northing_1, northing_2)
    assert area.east == max(easting_1, easting_2)
    assert area.south == min(northing_1, northing_2)
    assert area.west == min(easting_1, easting_2)


def test_area_ccs_factory_from_vertices_raises_error_given_different_zones(location_ccs_potsdam):
    location_other_zone = LocationCCS(
        northing=location_ccs_potsdam.northing, easting=location_ccs_potsdam.easting, zone=32
    )
    with pytest.raises(ValueError):
        AreaCCSFactory.from_vertices(location_ccs_potsdam, location_other_zone)


def test_area_ccs_factory_from_center_preserves_properties(location_ccs_potsdam):
    area = AreaCCSFactory.from_center(location=location_ccs_potsdam, radius_km=1.0)
    assert area.south < location_ccs_potsdam.northing < area.north
    assert area.west < location_ccs_potsdam.easting < area.east
    assert area.north - location_ccs_potsdam.northing == pytest.approx(location_ccs_potsdam.northing - area.south)
    assert area.east - location_ccs_potsdam.easting == pytest.approx(location_ccs_potsdam.easting - area.west)


def test_area_ccs_factory_from_boxlength_preserves_properties(location_ccs_potsdam):
    area = AreaCCSFactory.from_boxlength(location=location_ccs_potsdam, meridional_km=1.0, zonal_km=2.0)
    assert area.south < location_ccs_potsdam.northing < area.north
    assert area.west < location_ccs_potsdam.easting < area.east
    assert area.north - location_ccs_potsdam.northing == pytest.approx(location_ccs_potsdam.northing - area.south)
    assert area.east - location_ccs_potsdam.easting == pytest.approx(location_ccs_potsdam.easting - area.west)
    assert area.north - area.south == pytest.approx(1000.0)
    assert area.east - area.west == pytest.approx(2000.0)
