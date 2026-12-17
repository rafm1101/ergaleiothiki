"""Characterisation of box creation of the coordinate objects (WP0.5, updated in WP5).

The values pin the box of ADR 0003. Before WP5 the box was up to 0.65 % too small or too large (see
`docs/spikes/geodesy-accuracy.md`); the old values were, for 52 degrees and 10 km, north 52.09013372994427 and east
13.146214031701174.
"""

import pytest

from ergaleiothiki.perdix import AreaGCS, AreaGCSFactory, LocationCCS, LocationGCS


@pytest.mark.parametrize(
    ("latitude", "north", "east", "south", "west"),
    [
        (0.0, 0.09043694713940624, 13.089831528411953, -0.09043694713940624, 12.910168471588047),
        (52.0, 52.0898729320381, 13.145607001641597, 51.9101270679619, 12.854392998358403),
        (80.0, 80.08955739188397, 13.515637067173614, 79.91044260811603, 12.484362932826386),
        (-33.0, -32.9098316464089, 13.107005414711102, -33.0901683535911, 12.892994585288898),
    ],
)
def test_from_center_values(latitude, north, east, south, west):
    area = AreaGCSFactory.from_center(LocationGCS(latitude, 13.0), radius_km=10)
    assert (area.north, area.east, area.south, area.west) == pytest.approx((north, east, south, west), rel=1e-12)


def test_from_boxlength_uses_half_the_extent_per_direction():
    area = AreaGCSFactory.from_boxlength(LocationGCS(52.0, 13.0), meridional_km=10, zonal_km=20)
    assert area.north == pytest.approx(52.04493663837773, rel=1e-12)
    assert area.south == pytest.approx(51.95506336162227, rel=1e-12)
    # The same as for a radius of 10 km.
    assert area.east == pytest.approx(13.145607001641597, rel=1e-12)
    assert area.west == pytest.approx(12.854392998358403, rel=1e-12)


def test_inverted_area_is_rejected():
    with pytest.raises(ValueError):
        AreaGCS(north=-10, east=0, south=10, west=0)


def test_latitude_out_of_range_is_rejected():
    with pytest.raises(ValueError):
        LocationGCS(latitude=95, longitude=0)


def test_string_uses_hemisphere_letters():
    assert "S" in str(LocationGCS(-10, -20)) and "W" in str(LocationGCS(-10, -20))


def test_ccs_to_string_labels_the_easting():
    assert "Easting" in LocationCCS(5_700_000, 400_000, 25832).to_string()
