# Changelog

## 0.4.0 (2026-12-17)

### Breaking

- **CRS on every object.** `LocationGCS`, `AreaGCS` get `crs` (EPSG integer, default 4326). `LocationCCS` and `AreaCCS` take `crs` *instead of* `zone`; there is no default. `zone` is now a read-only property derived from the code (UTM and Gauß-Krüger codes of the table, else `None`). Migration: `zone=33` becomes `crs=25833` (ETRS89) or `crs=32633` (WGS 84).
- **Boxes change.** `AreaGCSFactory.from_center`, `from_boxlength` and `compute_square_around_center` now use the radii of curvature of the ellipsoid (ADR 0003). The old formula was off by about 0.65 % of the half side: for 52°N and a half side of 10 km, north was 52.09013 and is now 52.08987, east was 13.14621 and is now 13.14561. Over 100 km the old north edge was 646 m off. `docs/spikes/geodesy_accuracy.py` compares old and new against `pyproj.Geod`.
- **Validation.** Construction raises `ValueError` for non-finite numbers, latitude beyond 90°, north below south, west east of east, and a class that does not match the kind of a known code (`LocationGCS` with 25833). Odd but valid input is feedback: `check()`, logged at INFO.
- **Autoimport removed.** Names are exported explicitly (`__all__`). Remove `ergaleiothiki/_internal`. Importing the package no longer configures logging.
- **`compute_square_around_center`** returns the named tuple `Edges(west, east, south, north)`; the order is unchanged. `equatorial_radius` and `polar_radius` remain as an optional custom ellipsoid, and `ellipsoid=` is new.
- **`atlas._earth` is gone.** Its maths is in `ergaleiothiki.geodesy` (public). `str()` shows hemisphere letters (`10.000S`) and the CRS.

### Added

- `ergaleiothiki.crs` with `describe(code)` and the table `crs_table.json`; `ergaleiothiki.geodesy` with ellipsoids, radii of curvature, `box_edges`, `haversine_distance`, `geodesic_distance`.
- `compute_geodesic_distance` (Vincenty, haversine fallback marked in the result), `compute_planar_distance`.
- `bounds` (west, south, east, north), `__geo_interface__`, `in_axis_order()`, `check()`, `crs_info`.

### Fixed

- `LocationCCS.to_string` labelled the easting "Longitude". `__str__` printed `N` and `E` for negative values.
