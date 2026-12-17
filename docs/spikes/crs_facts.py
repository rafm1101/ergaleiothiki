"""Print the facts about the CRS codes in use, as pyproj reports them (development only).

Run: python docs/spikes/crs_facts.py
"""

from pyproj import CRS

CODES = (4326, 4258, 25832, 25833, 32632, 32633, 32232, 32233, 4647, 5650, 5651, 5652, 5653)
CODES += (31466, 31467, 31468, 31469, 5676, 5677, 5678, 5679)

print("| EPSG | Name | Axes | Ellipsoid | Datum |")
print("| ---: | :--- | :--- | :--- | :--- |")
for code in CODES:
    crs = CRS.from_epsg(code)
    axes = ", ".join(f"{axis.abbrev} ({axis.direction})" for axis in crs.axis_info)
    print(f"| {code} | {crs.name} | {axes} | {crs.ellipsoid.name} | {crs.datum.name} |")
