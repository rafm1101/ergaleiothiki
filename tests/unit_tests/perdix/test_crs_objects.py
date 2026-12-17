"""CRS, validation, feedback and interop of the coordinate objects (WP5.3 to WP5.5, ADR 0002)."""

import dataclasses
import logging
import math

import pytest

from ergaleiothiki.perdix import AreaCCS, AreaCCSFactory, AreaGCS, AreaGCSFactory, LocationCCS, LocationGCS


def test_gcs_objects_default_to_4326_and_accept_other_geographic_codes():
    assert LocationGCS(latitude=52, longitude=13).crs == 4326
    assert LocationGCS(latitude=52, longitude=13, crs=4258).crs == 4258
    assert AreaGCS(north=53, east=12, south=52, west=10, crs=4258).crs == 4258


def test_ccs_objects_have_no_default_crs():
    with pytest.raises(TypeError):
        LocationCCS(northing=1, easting=2)  # type: ignore[call-arg]


@pytest.mark.parametrize(
    "make",
    [
        lambda: LocationGCS(latitude=52, longitude=13, crs=25833),
        lambda: AreaGCS(north=53, east=12, south=52, west=10, crs=32633),
        lambda: LocationCCS(northing=5.8e6, easting=3.6e5, crs=4326),
        lambda: AreaCCS(north=5.8e6, east=3.7e5, south=5.7e6, west=3.6e5, crs=4258),
    ],
)
def test_a_class_that_does_not_match_the_kind_of_a_known_code_raises(make):
    with pytest.raises(ValueError, match="EPSG:"):
        make()


def test_an_unknown_code_is_accepted_by_either_class():
    assert LocationGCS(latitude=1, longitude=2, crs=2056).crs == 2056
    assert LocationCCS(northing=1, easting=2, crs=2056).zone is None


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_non_finite_numbers_raise(bad):
    with pytest.raises(ValueError, match="finite"):
        LocationGCS(latitude=bad, longitude=0)
    with pytest.raises(ValueError, match="finite"):
        LocationCCS(northing=0, easting=bad, crs=25833)
    with pytest.raises(ValueError, match="finite"):
        AreaGCS(north=bad, east=1, south=0, west=0)


@pytest.mark.parametrize("latitude", [90.0001, -91, 120])
def test_latitude_beyond_90_degrees_raises(latitude):
    with pytest.raises(ValueError, match="-90 and 90"):
        LocationGCS(latitude=latitude, longitude=0)
    with pytest.raises(ValueError, match="-90 and 90"):
        AreaGCS(north=latitude, east=1, south=0, west=0)


def test_inverted_areas_raise_and_degenerate_areas_do_not():
    with pytest.raises(ValueError, match="north"):
        AreaGCS(north=10, east=1, south=20, west=0)
    with pytest.raises(ValueError, match="west"):
        AreaGCS(north=20, east=0, south=10, west=1)
    with pytest.raises(ValueError, match="north"):
        AreaCCS(north=1, east=3, south=2, west=1, crs=25833)
    with pytest.raises(ValueError, match="west"):
        AreaCCS(north=3, east=1, south=2, west=2, crs=25833)
    assert AreaGCS(north=47, east=11, south=47, west=11).north == 47


def test_a_crs_must_be_an_integer():
    with pytest.raises(TypeError):
        LocationGCS(latitude=1, longitude=2, crs="4326")  # type: ignore[arg-type]


def test_zone_is_a_read_only_property_of_the_crs():
    location = LocationCCS(northing=5807232, easting=367917, crs=25833)
    assert location.zone == 33
    assert AreaCCS(north=2, east=2, south=1, west=1, crs=32632).zone == 32
    with pytest.raises(dataclasses.FrozenInstanceError):
        location.zone = 32  # type: ignore[misc]
    assert LocationCCS(northing=1, easting=2, crs=31467).zone == 3


def test_factories_carry_the_crs_and_refuse_mixed_ones():
    area = AreaGCSFactory.from_center(LocationGCS(52, 13, crs=4258), radius_km=1)
    assert area.crs == 4258
    assert AreaCCSFactory.from_center(LocationCCS(1e6, 5e5, crs=25832), radius_km=1).crs == 25832
    with pytest.raises(ValueError, match="different CRSs"):
        AreaGCSFactory.from_vertices(LocationGCS(1, 1, crs=4326), LocationGCS(2, 2, crs=4258))
    with pytest.raises(ValueError, match="same CRS"):
        AreaCCSFactory.from_vertices(LocationCCS(1, 1, crs=25832), LocationCCS(2, 2, crs=25833))


def test_the_box_uses_the_ellipsoid_of_the_crs_and_needs_one():
    wgs84 = AreaGCSFactory.from_center(LocationGCS(52, 13, crs=4326), radius_km=100)
    grs80 = AreaGCSFactory.from_center(LocationGCS(52, 13, crs=4258), radius_km=100)
    assert wgs84.north != grs80.north
    assert wgs84.north == pytest.approx(grs80.north, abs=1e-6)
    with pytest.raises(ValueError, match="ellipsoid of EPSG:2056 is unknown"):
        AreaGCSFactory.from_center(LocationGCS(47, 7, crs=2056), radius_km=1)
    assert AreaGCSFactory.from_center(LocationGCS(47, 7, crs=2056), radius_km=1, ellipsoid="WGS84").crs == 2056


def test_strings_use_hemisphere_letters_and_name_the_crs():
    assert str(LocationGCS(-10, -20)) == "GCS(4326): (10.000S, 20.000W)"
    assert str(LocationGCS(52.4, 13.07)) == "GCS(4326): (52.400N, 13.070E)"
    assert str(AreaGCS(north=-10, east=-20, south=-11, west=-21)) == "GCS(4326): (10.000S-11.000S, 21.000W--20.000W)"
    assert LocationCCS(5_700_000, 400_000, 25832).to_string() == "[25832] Northing: 5700000, Easting: 400000"


def test_check_reports_odd_but_valid_input_and_logs_it(caplog: pytest.LogCaptureFixture):
    with caplog.at_level(logging.INFO, logger="ergaleiothiki.perdix.coordinates"):
        location = LocationGCS(latitude=10, longitude=190)
    assert "190" in location.check()[0]
    assert "190" in caplog.text


def test_a_normal_object_has_no_findings(caplog: pytest.LogCaptureFixture):
    with caplog.at_level(logging.INFO):
        assert LocationGCS(52, 13).check() == ()
        assert LocationCCS(5807232, 367917, 25833).check() == ()
    assert caplog.text == ""


def test_germany_in_one_utm_zone_is_not_a_finding():
    """The icing atlas of Germany is entirely in UTM 32N: Goerlitz is about 410 km east of the central meridian."""
    assert LocationCCS(northing=5_660_000, easting=910_000, crs=25832).check() == ()


def test_an_easting_far_outside_the_zone_is_reported_and_swapped_axes_are_suspected():
    findings = LocationCCS(northing=367917, easting=5807232, crs=25833).check()
    assert len(findings) == 1
    assert "swapped" in findings[0]
    assert "central meridian" in findings[0]
    assert "swapped" not in LocationCCS(northing=9_999_999, easting=1_800_000, crs=25833).check()[0]


def test_a_zone_prefix_moves_the_expected_easting():
    assert LocationCCS(northing=5_807_232, easting=33_367_917, crs=5650).check() == ()
    assert LocationCCS(northing=5_807_232, easting=367_917, crs=5650).check() != ()


def test_a_northing_outside_the_range_is_reported():
    assert "northing" in LocationCCS(northing=-5, easting=500_000, crs=32633).check()[0]


def test_unknown_codes_give_no_findings():
    assert LocationCCS(northing=9e9, easting=9e9, crs=2056).check() == ()


def test_bounds_and_geo_interface_follow_the_x_y_convention():
    area = AreaGCS(north=53, east=12, south=52, west=10)
    assert area.bounds == (10, 52, 12, 53)
    assert area.__geo_interface__ == {
        "type": "Polygon",
        "coordinates": (((10, 52), (12, 52), (12, 53), (10, 53), (10, 52)),),
    }
    assert LocationGCS(latitude=52, longitude=13).__geo_interface__ == {"type": "Point", "coordinates": (13, 52)}
    assert LocationCCS(northing=5.8e6, easting=3.6e5, crs=25833).__geo_interface__["coordinates"] == (3.6e5, 5.8e6)
    assert AreaCCS(north=2, east=4, south=1, west=3, crs=25833).bounds == (3, 1, 4, 2)


def test_in_axis_order_follows_the_table():
    assert LocationGCS(52, 13).in_axis_order() == (52, 13)
    assert LocationCCS(northing=5.8e6, easting=3.6e5, crs=25833).in_axis_order() == (3.6e5, 5.8e6)
    assert LocationCCS(northing=5.8e6, easting=3.6e5, crs=5653).in_axis_order() == (5.8e6, 3.6e5)
    with pytest.raises(ValueError, match="axis order of EPSG:2056 is unknown"):
        LocationCCS(northing=1, easting=2, crs=2056).in_axis_order()


def test_the_crs_info_of_an_object_comes_from_the_table():
    assert LocationCCS(northing=5.8e6, easting=3.6e5, crs=5652).crs_info.note.startswith("similar to 25832")
