# Geodesy accuracy of the current box and distance code

Date: 2026-12-17. Script: `docs/spikes/geodesy_accuracy.py` (needs pyproj, development only; pyproj 3.8.0, `Geod` on the WGS 84 ellipsoid). Latitudes 0 to 80° in steps of 10°, half sides 100 m to 200 km.

## Result

```text
box current  : worst north edge   1296.851 m, worst east edge   1306.856 m
box curvature: worst north edge     31.285 m, worst east edge      0.000 m
box midpoint : worst north edge      0.167 m, worst east edge      0.000 m
haversine    : worst     1122.2 m, worst relative 0.5614%
```

Worst case per half side, north edge against the geodesic along the meridian (metres):

| Half side | current code | radii of curvature at the centre | meridional radius at the middle of the arc |
| ---: | ---: | ---: | ---: |
| 100 m | 0.64 | 0.00 | 0.00 |
| 1 km | 6.4 | 0.00 | 0.00 |
| 10 km | 64 | 0.08 | 0.00 |
| 50 km | 322 | 1.95 | 0.003 |
| 100 km | 646 | 7.8 | 0.02 |
| 200 km | 1297 | 31 | 0.17 |

## Reading

- The current code is wrong by about 0.65 % of the half side (6.4 m per km), at every latitude. It uses the geocentric radius for east-west and the polar radius for north-south, neither of which is the radius of an arc on the ellipsoid.
- With the radii of curvature the east-west edge is exact along the parallel by construction. The north-south edge needs the meridional radius at the *middle* of the arc to stay within 1 m up to 200 km.
- The east edge follows the parallel of the centre, not the geodesic. A geodesic starting eastward bends toward the pole; at 80°N and 200 km the two end points differ by kilometres, so this is a definition (ADR 0003), not an error.
- Haversine on the mean sphere differs from the geodesic by up to 0.56 % (about 1.1 km for the sizes tested).
