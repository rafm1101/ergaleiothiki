import json
import re

import pytest

from ergaleiothiki.crs import CrsInfo, describe, load_table


def test_a_geographic_row():
    info = describe(4258)
    assert (info.kind, info.family, info.ellipsoid, info.axes) == ("geographic", "GCS", "GRS80", "lat,lon")
    assert info.zone is None


@pytest.mark.parametrize(
    ("code", "family", "ellipsoid", "axes", "zone", "hemisphere"),
    [
        (25832, "UTM", "GRS80", "e,n", 32, "N"),
        (25833, "UTM", "GRS80", "e,n", 33, "N"),
        (32633, "UTM", "WGS84", "e,n", 33, "N"),
        (32733, "UTM", "WGS84", "e,n", 33, "S"),
        (32233, "UTM", "WGS72", "e,n", 33, "N"),
        (31466, "GK", "Bessel1841", "n,e", 2, "N"),
        (31469, "GK", "Bessel1841", "n,e", 5, "N"),
        (5676, "GK", "Bessel1841", "e,n", 2, "N"),
        (5679, "GK", "Bessel1841", "e,n", 5, "N"),
    ],
)
def test_regular_families_come_from_rules(code, family, ellipsoid, axes, zone, hemisphere):
    info = describe(code)
    assert (info.family, info.ellipsoid, info.axes, info.zone, info.hemisphere) == (
        family,
        ellipsoid,
        axes,
        zone,
        hemisphere,
    )
    assert info.kind == "projected"


def test_a_code_with_coordinates_switched_says_so_in_the_note():
    assert describe(5652).note == "similar to 25832 but with coordinates switched and zone prefix"
    assert describe(5652).axes == "n,e"
    assert describe(25832).axes == "e,n"
    assert describe(31466).note == "similar to 5676 but with coordinates switched"
    assert describe(5676).note == "similar to 31466 but with coordinates switched"


def test_an_unknown_code_is_accepted_and_says_nothing():
    info = describe(2056)
    assert info == CrsInfo(code=2056)
    assert not info.is_known
    assert info.zone is None
    assert info.central_meridian is None


@pytest.mark.parametrize("code", [32600, 32661, 25827, 25839, 31465, 31470, 5675, 5680])
def test_codes_just_outside_a_rule_are_unknown(code):
    assert not describe(code).is_known


@pytest.mark.parametrize("bad", [32633.0, "32633", None, True])
def test_a_code_must_be_an_integer(bad):
    with pytest.raises(TypeError):
        describe(bad)


@pytest.mark.parametrize(
    ("code", "meridian", "easting"),
    [(25832, 9.0, 500_000.0), (25833, 15.0, 500_000.0), (32631, 3.0, 500_000.0), (31467, 9.0, 3_500_000.0)],
)
def test_central_meridian_and_easting(code, meridian, easting):
    info = describe(code)
    assert info.central_meridian == meridian
    assert info.central_easting == easting


def test_the_zone_prefix_is_part_of_the_central_easting():
    assert describe(5652).central_easting == 32_500_000.0


def test_every_rule_note_and_ellipsoid_is_usable():
    from ergaleiothiki.geodesy import ELLIPSOIDS

    table = load_table()
    entries = list(table["rows"].values()) + table["rules"]
    assert all(entry["ellipsoid"] in ELLIPSOIDS for entry in entries)
    assert all(entry["axes"] in ("lat,lon", "e,n", "n,e") for entry in entries)
    assert json.dumps(table)


def test_the_table_agrees_with_pyproj():
    """Development only: every row and every code of every rule against pyproj."""
    pyproj = pytest.importorskip("pyproj")
    names = {"WGS 84": "WGS84", "GRS 1980": "GRS80", "WGS 72": "WGS72", "Bessel 1841": "Bessel1841"}
    table = load_table()
    codes = [int(code) for code in table["rows"]]
    for rule in table["rules"]:
        codes += range(rule["first"], rule["last"] + 1)
    for code in codes:
        info = describe(code)
        crs = pyproj.CRS.from_epsg(code)
        first = crs.axis_info[0].direction
        axes = "lat,lon" if crs.is_geographic else ("n,e" if first == "north" else "e,n")
        assert info.kind == ("geographic" if crs.is_geographic else "projected"), code
        assert info.ellipsoid == names[crs.ellipsoid.name], code
        assert info.axes == axes, code
        if info.family in ("UTM", "GK"):
            match = re.search(r"zone (\d+)([NS])?", crs.name)
            assert info.zone == int(match.group(1)), code
            assert info.hemisphere == (match.group(2) or "N"), code
            has_prefix = "zE-N" in crs.name or "N-zE" in crs.name or info.family == "GK"
            assert bool(info.zone_prefix) == has_prefix, code
