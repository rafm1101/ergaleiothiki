---
type: Architecture
title: "Architecture: ergaleiothiki"
status: draft
date: 2026-12-16
revision: 1
---

# Architecture: ergaleiothiki

ergaleiothiki provides small, dependency-free tools for coordinates on the earth: locations and areas with their coordinate reference system, boxes around a centre, and distances. It is the _North Star_ for decisions in this repository. Parts marked (target) describe the state after the work packages in `docs/plan/` (kept in the iris repository); the table in section 2.2 lists what differs today.

## 1. Design philosophy

- **Minimal dependencies.** Standard library only at runtime. `pyproj` may be used as a test oracle in development only.
- **Explicit CRS.** Every coordinate object states its CRS as an EPSG integer. The package knows a few families (WGS 84, ETRS89, UTM zones, Gauß-Krüger) and accepts any other EPSG code as an opaque identifier whose kind the caller states.
- **No conversion here.** Transformations between CRS live downstream (geopandas, pyproj). The package hands over clean values: `bounds` in the order of shapely and geopandas, `__geo_interface__`, the EPSG integer.
- **Precision is stated.** The meaning of a box and its accuracy are decided in an ADR and checked against a reference.
- **Small public surface.** One import path per concept; no autoimport, no private imports by other packages.

## 2. System model

### 2.1 Layers (target)

```mermaid
flowchart TB
  atlas["atlas: public functions (boxes, distances)"] --> perdix["perdix: coordinate objects and factories"]
  perdix --> crs["crs: EPSG registry"]
  perdix --> geodesy["geodesy: ellipsoid maths, constants"]
  atlas --> geodesy
```

`crs` and `geodesy` are leaves: they import nothing from the package. Third-party packages at runtime: none.

### 2.2 Today and target

| Aspect | Today | Target | Work package |
| :--- | :--- | :--- | :--- |
| Layering | `perdix.coordinates` imports `atlas._earth`, `atlas.earth` imports `perdix.coordinates` | `crs` and `geodesy` leaves; no cycle | WP5.1 |
| CRS | GCS has none; CCS has only `zone` | `crs` EPSG integer on all objects, validation | WP5.2, WP5.3 |
| Interop | None | `bounds`, `__geo_interface__`, `crs` | WP5.4 |
| Box maths | Geocentric radius times cosine of latitude; estimated error 0.3 to 0.4 percent at 52°N | Ellipsoidal radii of curvature, checked against `pyproj.Geod` | WP5.6 |
| Tuple orders | `AreaGCS` (north, east, south, west); `compute_square_around_center` (west, east, south, north); shapely (west, south, east, north) | Named tuple for the function; `bounds` for shapely | WP5.4, WP5.5 |
| Autoimport | Present | Removed | WP5.7 |

## 3. The decision hierarchy

| Level | Component | Purpose | Persistence |
| :--- | :--- | :--- | :--- |
| 1 | `docs/ARCHITECTURE.md` | Principles and the North Star | Permanent |
| 2 | `docs/adr/` | Specific, versioned decisions | Permanent (historical) |
| 3 | `docs/CODING_CONVENTIONS.md`, `docs/GLOSSARY.md`, `docs/REQUIREMENTS.md` | How code is written, what words mean, what is required | Persistent, revised |
| 4 | `docs/plan/` | A pointer to the plan in the iris repository | Per initiative |

A higher level wins over a lower one. A user-visible behaviour change is an ADR first.
