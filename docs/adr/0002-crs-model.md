---
type: ADR
id: "0002"
title: "CRS model"
status: active
provisional: false
date: 2026-12-17
replaces: []
superseded_by: null
depends_on: ["0004"]
evidence: ["spikes/crs-facts.md"]
blocked_by: []
---

# ADR-0002: CRS model

## Context
Coordinates are identified by a CRS today only through the class (`GCS`, `CCS`) and a UTM zone. The owner works with geographic codes (4326, 4258), UTM in several variants (25832/25833, 32632/32633, the old WGS 72 codes 32232/32233, and the northing-first 5651 to 5653) and Gauss-Krueger (31466 to 31469, 5676 to 5679). Axis order differs between codes of the same family, and Gauss-Krueger sits on another ellipsoid ([evidence](../spikes/crs-facts.md)). ergaleiothiki stores and labels coordinates; projection maths belongs to other applications.

## Decision
1. A CRS is an EPSG integer. No WKT, no strings, no `pyproj` at runtime. 4326 and 4258 are different integers and nothing converts between them.
2. What is known about a code lives in a table, not in code: a JSON file shipped as package data, read with `importlib.resources`. An entry has `kind` (`geographic` or `projected`), `family` (`GCS`, `UTM`, `GK`), `ellipsoid` as a short form (`WGS84`, `GRS80`, `WGS72`, `Bessel1841`), `axes` (`lat,lon`, `e,n` or `n,e`), `zone`, `hemisphere`, `zone_prefix` (the easting carries the zone) and a free-text `note`. Adding a CRS adds a row.
3. Regular families are rules in the table, not rows: 326xx and 327xx (WGS 84 UTM), 322xx and 323xx (WGS 72 UTM), 258xx (ETRS89 UTM, zones 28 to 38), 31466 to 31469 (Gauss-Krueger, zone = code − 31464) and 5676 to 5679 (zone = code − 5674). Irregular codes (4326, 4258, 4647, 5650 to 5653) are rows.
4. `note` states the relation to a similar code in one phrase, for example "similar to 25832 but with coordinates switched". No relation structure beyond that.
5. Unknown codes are accepted. Everything the table would say about them is `None`. Functions that need such a property (an ellipsoid for a distance) raise a `ValueError` that names the missing property; nothing else is affected.
6. Objects are created with keyword arguments. `bounds` and `__geo_interface__` always use x, y (west, south, east, north; easting, northing), as shapely and GeoJSON do. `in_axis_order()` gives the order that the CRS defines, from the table.
7. Plausibility is feedback, not error. `check()` returns findings (an easting far from the central meridian of its zone, with a hint when northing and easting look swapped; a longitude beyond ±180°; a northing outside 0 to 10,000,000 m) and the same text is logged at INFO through the module logger. A coordinate outside its nominal zone is normal (one UTM 32N for all of Germany), so it never raises. Hard errors are a non-finite number, a latitude beyond ±90°, a class that does not match the kind of a known code, and an area with north below south or west east of east.
8. Vertical CRSs are out of scope.
9. A test checks the table against `pyproj` (name, axes, ellipsoid, zone) for every row and for one code per rule; `pyproj` is a development dependency only.

## Activation criteria (decision boundary)
**Firm now:** items 1 to 9 and the two raising cases below. A class that does not match the kind of a known code (`LocationGCS` with 25833) raises `ValueError` (owner decision 2026-12-17). An area with north below south or west east of east raises `ValueError` (owner decision 2026-12-17; G1 met).

**Provisional parts and gates**

| Gate | Condition (measurable) | Evidence source | If the condition fails |
| :--- | :--- | :--- | :--- |
| G1 | The owner confirms in writing that an area with north below south or west east of east raises | Owner note in this ADR | It becomes feedback; the code does not rely on it until then |

G1 met 2026-12-17: owner note "Raise for inverted boxes".

**Active when:** G1 is met (it is) or waived with a written note, and the human sets `status: active` and `provisional: false` (ADR 0001).

## Rationale
The integer is what downstream packages already pass around. A table keeps the knowledge that changes (new codes) out of the code. Feedback instead of errors follows from how the data is used: Germany-wide products in one zone are legitimate.

## Consequences
Pro: new CRSs need no code; no runtime dependency; unknown codes do not block work.
Con: the table can drift from EPSG, hence item 9; a typo in a row goes unnoticed without that test.

## Alternatives considered
`pyproj.CRS` objects (heavy runtime dependency, rejected earlier by the owner); a CRS enumeration in code (every new code needs a release); a relation graph between codes (more than the owner needs).

## Related
ADR 0003, ADR 0004; `iris:0002` records the vertical CRS of a DEM tile in the sidecar, not here.
