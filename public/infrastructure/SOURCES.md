# NSW railway infrastructure

## Rossmore / Leppington

- Source: [Railway – NSW Transport Theme – GDA2020 Service](https://data.nsw.gov.au/data/dataset/1-4fcf7db1846747db854670ced8765381)
- Feature service: [NSW Transport Theme, Railway, layer 7](https://portal.spatial.nsw.gov.au/server/rest/services/NSW_Transport_Theme_multiCRS/FeatureServer/7)
- Attribution: © State of New South Wales (DCS Spatial Services), extracted 29 December 2026. Source metadata identifies Creative Commons terms; the extract preserves the source feature geometries and attributes. See the linked dataset terms.
- Query: envelope `150.78,-33.96,150.81,-33.94`, input/output SR 4326, spatial relationship Intersects, where `1=1`, output fields `OBJECTID,classsubtype,operationalstatus,railwayname,railontype`, return geometry, geometry precision 6, GeoJSON.
- Retrieved 56 features, 495 coordinates, all in the returned LineString format. No new line segments or service routes created.
- The API can return the full length of intersecting features; those features are retained as returned rather than redrawing them or clipping the data.
- The data are displayed independently of the OSM basemap at overview and intermediate scales. This overlay is not a network-wide physical-track inventory and does not establish an individual vehicle's exact track or current operational status.

This data is separate from the application's software licence.
