-- Only demo/test seeds link public OSM road points to fictional communities.
CREATE TABLE regional_destinations (
    place_id INTEGER PRIMARY KEY REFERENCES places(id),
    source_ref TEXT NOT NULL UNIQUE,
    road_node INTEGER NOT NULL UNIQUE,
    offset_metres INTEGER NOT NULL CHECK(offset_metres BETWEEN 0 AND 600),
    community_id INTEGER UNIQUE REFERENCES communities(id)
) STRICT;
CREATE TABLE place_aliases (
    place_id INTEGER NOT NULL REFERENCES regional_destinations(place_id),
    alias TEXT NOT NULL,
    PRIMARY KEY(place_id,alias)
) STRICT;
