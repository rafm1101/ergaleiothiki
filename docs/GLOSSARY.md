---
type: GLOSSARY
id: "G-000"
title: "Glossary: ergaleiothiki"
status: draft
date: 2026-12-16
revision: 1
---

# Glossary

One definition per term. `[PROPOSED]` marks a term whose meaning depends on a decision that is not yet recorded as an ADR.

## 1. Coordinates

| Term | Definition | Lives in |
| :--- | :--- | :--- |
| **CRS** | Coordinate reference system: how numbers map to places on the earth. | Concept |
| **EPSG code** | The integer that identifies a CRS in the EPSG registry, for example 4326. Used as the identifier of a CRS here. | `crs` |
| **GCS** | Geographic coordinate system: latitude and longitude in degrees. Default EPSG:4326. | `perdix` |
| **CCS** | Cartesian (projected) coordinate system: northing and easting in metres. | `perdix` |
| **UTM** | Universal Transverse Mercator: projected systems in zones of six degrees. EPSG 326xx (north) and 327xx (south) for WGS 84, 322xx and 323xx for WGS 72, 258xx for ETRS89, plus codes with the zone prefix or with northing first (4647, 5649 to 5653). | `crs` |
| **Gauß-Krüger** | Projected systems of the German DHDN datum on the Bessel ellipsoid, zones of three degrees: EPSG 31466 to 31469 (northing first) and 5676 to 5679 (easting first). The easting carries the zone as a prefix. | `crs` |
| **Unknown code** | An EPSG code that is in no row and no rule of the table. It is accepted and carried; every property the table would give is `None`, the class says whether it is geographic or projected, and a function that needs a missing property raises a `ValueError` that names it. | `crs` |
| **CRS table** | `crs_table.json`: rows for irregular codes, rules for regular families, a `note` for the relation to a similar code. | `crs` |
| **Finding** | Feedback from `check()` about a value that looks odd but is valid, for example an easting far from its zone. Logged at INFO, never raised. | `perdix` |
| **Zone** | The UTM or Gauß-Krüger zone number, a read-only property derived from the EPSG code. | `perdix` |

## 2. Objects

| Term | Definition | Lives in |
| :--- | :--- | :--- |
| **Location** | One point: `LocationGCS` (latitude, longitude) or `LocationCCS` (northing, easting, crs). | `perdix` |
| **Area** | A rectangle with north, east, south and west edges: `AreaGCS` or `AreaCCS`. | `perdix` |
| **Factory** | A class with constructors for areas: `from_bounds`, `from_vertices`, `from_center`, `from_boxlength`. | `perdix` |
| **Box** | An area built around a centre by an extent in each direction. `radius_km` is the distance from the centre to each edge, along the meridian for the north and south edges and along the parallel of the centre for the east and west edges (ADR 0003). | `atlas`, `perdix` |
| **Bounds** | The edges in the order west, south, east, north, as shapely and geopandas expect. | `perdix` |

## 3. Earth model

| Term | Definition | Lives in |
| :--- | :--- | :--- |
| **Ellipsoid** | The earth as an oblate spheroid, defined by equatorial radius and flattening, named by a short form: `WGS84`, `GRS80`, `WGS72`, `Bessel1841`. | `geodesy` |
| **Radii of curvature** | The meridional radius M and the prime-vertical radius N: the radii that turn an arc length into a latitude and a longitude difference. | `geodesy` |
| **Haversine distance** | The great-circle distance between two points on a sphere of the mean radius; up to 0.56 % off the ellipsoid. | `geodesy` |
| **Geodesic distance** | The shortest distance on the ellipsoid, by Vincenty's inverse formula; for nearly antipodal points the haversine distance is returned and marked. | `geodesy` |

## 4. Packages

| Term | Definition |
| :--- | :--- |
| **atlas** | Public functions that work on the earth model: boxes and distances. |
| **perdix** | Coordinate objects and their factories. |
| **crs**, **geodesy** | Leaf modules: the table of EPSG codes, and the ellipsoid maths. |

## 5. Accepted acronyms in code

`crs`, `epsg`, `gcs`, `ccs`, `utm`, `dem`; `ds` and `da` as local variables. See `CODING_CONVENTIONS.md`.
