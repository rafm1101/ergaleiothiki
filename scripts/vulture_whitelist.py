# Names that vulture cannot see being used. Not executed; vulture only reads it.
# Public API of ergaleiothiki, used by downstream packages:
compute_square_around_center
compute_haversine_distance
Coordinate.to_string
LocationGCS.to_string
AreaGCS.to_string
LocationCCS.to_string
AreaCCS.to_string
AreaGCSFactory
AreaGCSFactory.from_bounds
AreaGCSFactory.from_vertices
AreaGCSFactory.from_center
AreaGCSFactory.from_boxlength
AreaCCSFactory
AreaCCSFactory.from_bounds
AreaCCSFactory.from_vertices
AreaCCSFactory.from_center
AreaCCSFactory.from_boxlength

# WP5: public API of the coordinate objects and the CRS table.
GeodesicDistance.km
LocationGCS.in_axis_order
LocationCCS.in_axis_order
LocationGCS.latitude_radians
LocationGCS.longitude_radians
LocationGCS.__geo_interface__
AreaGCS.__geo_interface__
LocationCCS.__geo_interface__
AreaCCS.__geo_interface__
CrsInfo.is_known
CrsInfo.central_meridian
CrsInfo.hemisphere
CrsInfo.note
Coordinate.crs_info
Coordinate.check
compute_geodesic_distance
compute_planar_distance
