"""Characterisation of box creation and of known defects of the coordinate objects (WP0.5).

Passing tests pin current behaviour. Tests marked `xfail(strict=True)` state the intended behaviour and name the task
that fixes it; when it lands the test passes, strict mode fails it, and the marker is removed.
"""

import pytest

from ergaleiothiki.perdix import AreaGCS, AreaGCSFactory, LocationCCS, LocationGCS


@pytest.mark.parametrize(
    ("latitude", "north", "east", "south", "west"),
    [
        (0.0, 0.09013372994427096, 13.089831528411953, -0.09013372994427096, 12.910168471588047),
        (52.0, 52.09013372994427, 13.146214031701174, 51.90986627005573, 12.853785968298826),
        (80.0, 80.09013372994427, 13.519006385168726, 79.90986627005573, 12.480993614831274),
        (-33.0, -32.90986627005573, 13.107217821947556, -33.09013372994427, 12.892782178052444),
    ],
)
def test_from_center_values(latitude, north, east, south, west):
    area = AreaGCSFactory.from_center(LocationGCS(latitude, 13.0), radius_km=10)
    assert (area.north, area.east, area.south, area.west) == pytest.approx((north, east, south, west), rel=1e-12)


def test_from_boxlength_uses_half_the_extent_per_direction():
    area = AreaGCSFactory.from_boxlength(LocationGCS(52.0, 13.0), meridional_km=10, zonal_km=20)
    assert area.north == pytest.approx(52.045066864972135, rel=1e-12)
    assert area.south == pytest.approx(51.954933135027865, rel=1e-12)
    assert area.east == pytest.approx(13.146214031701174, rel=1e-12)  # same as radius 10 km
    assert area.west == pytest.approx(12.853785968298826, rel=1e-12)


# --- Known defects (intended behaviour, marked until fixed) --------------------------------------------------------


@pytest.mark.xfail(strict=True, reason="WP5.3: AreaGCS is not validated; north below south is accepted")
def test_inverted_area_is_rejected():
    with pytest.raises(ValueError):
        AreaGCS(north=-10, east=0, south=10, west=0)


@pytest.mark.xfail(strict=True, reason="WP5.3: latitudes beyond 90 degrees are accepted")
def test_latitude_out_of_range_is_rejected():
    with pytest.raises(ValueError):
        LocationGCS(latitude=95, longitude=0)


@pytest.mark.xfail(strict=True, reason="WP5.5: __str__ prints N and E for negative values")
def test_string_uses_hemisphere_letters():
    assert "S" in str(LocationGCS(-10, -20)) and "W" in str(LocationGCS(-10, -20))


@pytest.mark.xfail(strict=True, reason="WP5.5: to_string labels the easting 'Longitude'")
def test_ccs_to_string_labels_the_easting():
    assert "Easting" in LocationCCS(5_700_000, 400_000, 32).to_string()
