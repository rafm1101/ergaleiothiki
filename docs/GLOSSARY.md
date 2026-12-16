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
| **EPSG code** | The integer that identifies a CRS in the EPSG registry, for example 4326. Used as the identifier of a CRS here. | `crs` [PROPOSED] |
| **GCS** | Geographic coordinate system: latitude and longitude in degrees. Default EPSG:4326. | `perdix` |
| **CCS** | Cartesian (projected) coordinate system: northing and easting in metres. | `perdix` |
| **UTM** | Universal Transverse Mercator: projected systems in zones of six degrees. EPSG 326xx (north) and 327xx (south) for WGS 84, 258xx for ETRS89. | `crs` [PROPOSED] |
| **Gauß-Krüger** | Projected systems of the German DHDN datum, EPSG 31466 to 31469. | `crs` [PROPOSED] |
| **Opaque code** | An EPSG code outside the known families. It is accepted and carried; the caller states whether it is geographic or projected. | `crs` [PROPOSED] |
| **Zone** | The UTM zone number. Today a field of the CCS objects; later derived from the EPSG code, for UTM codes only [PROPOSED]. | `perdix` |

## 2. Objects

| Term | Definition | Lives in |
| :--- | :--- | :--- |
| **Location** | One point: `LocationGCS` (latitude, longitude) or `LocationCCS` (northing, easting, zone). | `perdix` |
| **Area** | A rectangle with north, east, south and west edges: `AreaGCS` or `AreaCCS`. | `perdix` |
| **Factory** | A class with constructors for areas: `from_bounds`, `from_vertices`, `from_center`, `from_boxlength`. | `perdix` |
| **Box** | An area built around a centre by an extent in each direction. `radius_km` is the distance from the centre to each edge. Its exact meaning is decided in an ADR [PROPOSED]. | `atlas`, `perdix` |
| **Bounds** | The edges in the order west, south, east, north, as shapely and geopandas expect [PROPOSED]. | `perdix` |

## 3. Earth model

| Term | Definition | Lives in |
| :--- | :--- | :--- |
| **Ellipsoid** | The earth as an oblate spheroid, defined by equatorial and polar radius (WGS 84: 6378.137 km and 6356.7523 km). | `atlas` |
| **Geocentric radius** | The distance from the earth's centre to the surface at a latitude. | `atlas` |
| **Haversine distance** | The great-circle distance between two points on a sphere of the mean radius. | `atlas` |

## 4. Packages

| Term | Definition |
| :--- | :--- |
| **atlas** | Public functions that work on the earth model: boxes and distances. |
| **perdix** | Coordinate objects and their factories. |
| **crs**, **geodesy** | Leaf modules planned in WP5.1: the EPSG registry, and the ellipsoid maths. |

## 5. Accepted acronyms in code

`crs`, `epsg`, `gcs`, `ccs`, `utm`, `dem`; `ds` and `da` as local variables. See `CODING_CONVENTIONS.md`.
