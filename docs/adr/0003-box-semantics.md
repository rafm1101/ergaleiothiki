---
type: ADR
id: "0003"
title: "Box semantics and accuracy"
status: draft
provisional: true
date: 2026-12-17
replaces: []
superseded_by: null
depends_on: ["0002"]
evidence: ["spikes/geodesy-accuracy.md"]
blocked_by: ["G2"]
---

# ADR-0003: Box semantics and accuracy

## Context
`compute_square_around_center` places the edges with the geocentric radius for east-west and the polar radius for north-south. Measured against `pyproj.Geod`, that is wrong by about 0.65 % of the half side at every latitude, 1.3 km at 200 km ([evidence](../spikes/geodesy-accuracy.md)). `compute_haversine_distance` is a sphere: up to 0.56 % off. Neither says what a box *is*.

## Decision
1. A box is a rectangle in latitude and longitude. Its half side `d` (parameter `radius` today, in km) is measured from the centre to the north and south edges along the meridian, and to the east and west edges along the parallel of the centre. It is not a geodesic square.
2. The ellipsoid comes from the CRS of the location (ADR 0002), as constants for the short forms in the `geodesy` module; it can be given explicitly. If it is neither known nor given, the function raises `ValueError`.
3. East and west edges: longitude offset `d / (N cos φ)` with the prime-vertical radius `N`. North and south edges: latitude offset from the meridional radius `M` evaluated at the middle of the arc, iterated three times.
4. Tolerance: at most 1 m on any edge for half sides up to 100 km, any latitude from 0 to 80°. Measured with the formulas of item 3: 0.02 m at 100 km, 0.17 m at 200 km. The current code: 646 m at 100 km.
5. Distances. For geographic coordinates `compute_geodesic_distance` is Vincenty's inverse formula on the ellipsoid; near antipodal points, where it does not converge, it falls back to the haversine distance and says so in its return value. `compute_haversine_distance` stays as the documented spherical approximation. For projected coordinates the distance is planar, in the unit of the CRS.
6. The box and the distances are checked against `pyproj.Geod` in tests, over latitudes 0 to 80° and sizes 100 m to 200 km.

## Activation criteria (decision boundary)
**Firm now:** items 1 to 4 (measured; G1 met).

**Provisional parts and gates**

| Gate | Condition (measurable) | Evidence source | If the condition fails |
| :--- | :--- | :--- | :--- |
| G1 | The owner accepts the box definition of item 1 (parallel for east-west, meridian for north-south) and the tolerance of item 4 | Owner note in this ADR | Another definition (geodesic edges) is written as a new ADR; box code waits |

G1 met 2026-12-17: owner note "Follow meridians", read as acceptance of item 1 (a box bounded by meridians and parallels); the tolerance of item 4 was not objected to.
| G2 | Vincenty inverse matches `pyproj.Geod` within 1 mm on the test pairs of item 6, and the fallback near antipodal points is tested | WP5.6 tests | Keep haversine as the only distance and document its error |

**Active when:** every gate is met or waived with a written note, and the human sets `status: active` and `provisional: false`.

## Rationale
The parallel is where an east-west length is well defined by one radius; the geodesic bends toward the pole (at 80°N and 200 km the end points differ by kilometres), which would make the box depend on the point chosen. The measured error of the current code is a systematic 0.65 %, far above what a 30 m DEM needs for clipping, but it is not a property anyone chose.

## Consequences
Pro: a stated meaning, a measured error, no `pyproj` at runtime. Con: boxes grow by up to 0.65 % relative to today (a behaviour change, in the changelog, WP5.8); Vincenty needs a fallback.

## Alternatives considered
Geodesic edges (box depends on azimuth conventions); the sphere (error 0.56 %); the exact meridian arc by series (not needed within the tolerance).

## Related
ADR 0002, ADR 0004.
