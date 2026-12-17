# CRS facts as reported by pyproj

Date: 2026-12-17. Script: `docs/spikes/crs_facts.py` (pyproj 3.8.0, development only). The table of ergaleiothiki is checked against pyproj in a test; this file is the evidence for its first rows.

| EPSG | Name | Axes | Ellipsoid | Datum |
| ---: | :--- | :--- | :--- | :--- |
| 4326 | WGS 84 | Lat (north), Lon (east) | WGS 84 | World Geodetic System 1984 ensemble |
| 4258 | ETRS89 | Lat (north), Lon (east) | GRS 1980 | European Terrestrial Reference System 1989 ensemble |
| 25832 | ETRS89 / UTM zone 32N | E (east), N (north) | GRS 1980 | European Terrestrial Reference System 1989 ensemble |
| 25833 | ETRS89 / UTM zone 33N | E (east), N (north) | GRS 1980 | European Terrestrial Reference System 1989 ensemble |
| 32632 | WGS 84 / UTM zone 32N | E (east), N (north) | WGS 84 | World Geodetic System 1984 ensemble |
| 32633 | WGS 84 / UTM zone 33N | E (east), N (north) | WGS 84 | World Geodetic System 1984 ensemble |
| 32232 | WGS 72 / UTM zone 32N | E (east), N (north) | WGS 72 | World Geodetic System 1972 |
| 32233 | WGS 72 / UTM zone 33N | E (east), N (north) | WGS 72 | World Geodetic System 1972 |
| 4647 | ETRS89 / UTM zone 32N (zE-N) | E (east), N (north) | GRS 1980 | European Terrestrial Reference System 1989 ensemble |
| 5650 | ETRS89 / UTM zone 33N (zE-N) | E (east), N (north) | GRS 1980 | European Terrestrial Reference System 1989 ensemble |
| 5651 | ETRS89 / UTM zone 31N (N-zE) | N (north), E (east) | GRS 1980 | European Terrestrial Reference System 1989 ensemble |
| 5652 | ETRS89 / UTM zone 32N (N-zE) | N (north), E (east) | GRS 1980 | European Terrestrial Reference System 1989 ensemble |
| 5653 | ETRS89 / UTM zone 33N (N-zE) | N (north), E (east) | GRS 1980 | European Terrestrial Reference System 1989 ensemble |
| 31466 | DHDN / 3-degree Gauss-Kruger zone 2 | X (north), Y (east) | Bessel 1841 | Deutsches Hauptdreiecksnetz |
| 31467 | DHDN / 3-degree Gauss-Kruger zone 3 | X (north), Y (east) | Bessel 1841 | Deutsches Hauptdreiecksnetz |
| 31468 | DHDN / 3-degree Gauss-Kruger zone 4 | X (north), Y (east) | Bessel 1841 | Deutsches Hauptdreiecksnetz |
| 31469 | DHDN / 3-degree Gauss-Kruger zone 5 | X (north), Y (east) | Bessel 1841 | Deutsches Hauptdreiecksnetz |
| 5676 | DHDN / 3-degree Gauss-Kruger zone 2 (E-N) | E (east), N (north) | Bessel 1841 | Deutsches Hauptdreiecksnetz |
| 5677 | DHDN / 3-degree Gauss-Kruger zone 3 (E-N) | E (east), N (north) | Bessel 1841 | Deutsches Hauptdreiecksnetz |
| 5678 | DHDN / 3-degree Gauss-Kruger zone 4 (E-N) | E (east), N (north) | Bessel 1841 | Deutsches Hauptdreiecksnetz |
| 5679 | DHDN / 3-degree Gauss-Kruger zone 5 (E-N) | E (east), N (north) | Bessel 1841 | Deutsches Hauptdreiecksnetz |

## Reading

- Axis order differs *within* a family: 25832 and 5652 are the same projection, easting first and northing first; 31466 (`X`, `Y`: northing first) and 5676 (easting first) likewise. So the order is a property of the code and cannot be derived from the family.
- 4647, 5650 (zE-N) and 5651 to 5653 (N-zE) are the UTM variants with the zone prefix in the easting; 5652 is zone 32.
- 32232 and 32233 are WGS 72 UTM (north), the old datum the owner named as a hint.
- Gauss-Krueger (DHDN) is on Bessel 1841, the UTM codes on GRS 1980 or WGS 84.
