---
type: Guide
id: "crs-table"
title: "The CRS table"
status: draft
date: 2026-12-17
---

# The CRS table

`ergaleiothiki/crs/crs_table.json` is everything the package knows about EPSG codes (ADR 0002). `describe(code)` returns a `CrsInfo`; for a code that is in no row and no rule, every field except `code` is `None`.

## Fields

| Field | Values | Meaning |
| :--- | :--- | :--- |
| `kind` | `geographic`, `projected` | What the class must be: `LocationGCS` and `AreaGCS` for geographic, `LocationCCS` and `AreaCCS` for projected. A mismatch raises. |
| `family` | `GCS`, `UTM`, `GK` | `GK` is Gauß-Krüger. |
| `ellipsoid` | `WGS84`, `GRS80`, `WGS72`, `Bessel1841` | Short form; the constants are in `ergaleiothiki.geodesy.ELLIPSOIDS`. |
| `axes` | `lat,lon`, `e,n`, `n,e` | Coordinate order the code defines. |
| `zone`, `hemisphere` | number, `N` or `S` | UTM and Gauß-Krüger. |
| `zone_prefix` | `true` | The easting carries the zone as a prefix (`33 367917`). |
| `note` | text | Relation to a similar code, for example "similar to 25832 but with coordinates switched and zone prefix". |

## Add a code

- **One irregular code:** add a row under `rows`, with the code as a string key.
- **A regular family:** add a rule under `rules`: `first` and `last` code, `zone_offset` (zone = code − offset), and the fields above. A note may contain `{counterpart}`, which becomes the code plus `counterpart_offset`.

`tests/unit_tests/crs/test_crs.py::test_the_table_agrees_with_pyproj` checks every row and every code of every rule against `pyproj` (name, axes, ellipsoid, zone, hemisphere, prefix). Run it after every change; it needs `pyproj`, which is a development dependency only.

## Currently in the table

4326, 4258; UTM: 326xx, 327xx, 322xx, 323xx, 25828 to 25838, 4647, 5649 to 5653; Gauß-Krüger: 31466 to 31469 and 5676 to 5679.

## What a `CrsInfo` does not do

It does not project. Converting between CRSs is a task for other applications. Vertical CRSs are out of scope.
