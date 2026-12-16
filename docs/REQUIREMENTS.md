---
type: Requirements
id: "REQ-000"
title: "Requirements: ergaleiothiki"
status: draft
date: 2026-12-16
revision: 1
---

# Requirements

Numbered so that ADRs, tests and plan tasks can cite them. Goals refer to the strategic plan in `docs/plan/` of the iris repository.

## 1. Functional

| ID | Requirement | Goal |
| :--- | :--- | :--- |
| FR-1 | Every location and area states its CRS as an EPSG integer. GCS objects default to 4326. | G5 |
| FR-2 | Construction validates input: latitude and longitude ranges, north not below south, west not east of east, geographic CRS for GCS objects and projected CRS for CCS objects. | G5 |
| FR-3 | The known families are WGS 84 (4326), ETRS89 (4258), UTM on WGS 84 (326xx, 327xx) and ETRS89 (258xx), and Gauß-Krüger (31466 to 31469). Any other EPSG code is accepted as opaque, with the kind given by the caller. | G5 |
| FR-4 | Areas and locations expose `bounds` as (west, south, east, north), `__geo_interface__` and the `crs` integer, so that geopandas and shapely accept them without a conversion step in this package. | G5 |
| FR-5 | A box around a centre uses ellipsoidal radii of curvature and agrees with `pyproj.Geod` within the tolerance set in ADR `0003`. | G5 |
| FR-6 | A box stays within one CRS, also when it extends beyond the nominal limits of a UTM zone. | Scope |
| FR-7 | `zone` remains readable for UTM codes, and is not defined for other codes. | G5 |

## 2. Non-functional

| ID | Requirement | Goal |
| :--- | :--- | :--- |
| NFR-1 | The standard library only at runtime; `pyproj` in development only. | G6 |
| NFR-2 | No import cycle between `atlas` and `perdix`; enforced by import-linter. | G6 |
| NFR-3 | Importing the package has no side effects and no autoimport. | G6 |
| NFR-4 | Python 3.13 or later. | Constraint |
| NFR-5 | The pre-commit gate passes: ruff, mypy, vulture, docsig, import-linter, nbstripout. | G6 |
| NFR-6 | A change to the public API or the meaning of a box is recorded as an ADR before code relies on it. | G7 |

## 3. Out of scope

Conversion between CRS, datum transformations, boxes crossing the antimeridian, boxes spanning several CRS definitions.
