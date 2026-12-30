CREATE TABLE places (
 id INTEGER PRIMARY KEY,
 public_id TEXT NOT NULL UNIQUE,
 name_en TEXT NOT NULL, name_ne TEXT NOT NULL,
 district TEXT NOT NULL, municipality TEXT NOT NULL,
 latitude REAL NOT NULL CHECK(latitude BETWEEN -90 AND 90),
 longitude REAL NOT NULL CHECK(longitude BETWEEN -180 AND 180),
 precision INTEGER NOT NULL CHECK(precision BETWEEN 0 AND 5),
 source TEXT NOT NULL,
 verification_status TEXT NOT NULL CHECK(verification_status IN ('verified','pending','demo')),
 verified_at INTEGER,
 status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','inactive')),
 CHECK(latitude=round(latitude,precision) AND longitude=round(longitude,precision))
) STRICT;
CREATE TABLE meeting_points (
 id INTEGER PRIMARY KEY,
 public_id TEXT NOT NULL UNIQUE,
 community_id INTEGER NOT NULL REFERENCES communities(id),
 name_en TEXT NOT NULL, name_ne TEXT NOT NULL,
 latitude REAL NOT NULL CHECK(latitude BETWEEN -90 AND 90 AND latitude=round(latitude,5)),
 longitude REAL NOT NULL CHECK(longitude BETWEEN -180 AND 180 AND longitude=round(longitude,5)),
 accuracy_metres INTEGER NOT NULL CHECK(accuracy_metres>0),
 point_type TEXT NOT NULL CHECK(point_type IN ('reception','entrance','parking','collection','hall','visitor')),
 access_notes TEXT NOT NULL,
 car_access INTEGER NOT NULL CHECK(car_access IN (0,1)),
 taxi_access INTEGER NOT NULL CHECK(taxi_access IN (0,1)),
 is_primary INTEGER NOT NULL CHECK(is_primary IN (0,1)),
 source_reference TEXT NOT NULL CHECK(length(trim(source_reference))>0),
 consent_reference TEXT NOT NULL CHECK(length(trim(consent_reference))>0),
 verification_status TEXT NOT NULL DEFAULT 'draft' CHECK(verification_status IN ('draft','pending','verified','changes','withdrawn')),
 created_by INTEGER NOT NULL REFERENCES users(id),
 editor INTEGER NOT NULL REFERENCES users(id),
 verified_by INTEGER REFERENCES users(id),
 verified_at INTEGER, expires_at INTEGER NOT NULL, withdrawn_at INTEGER,
 version INTEGER NOT NULL DEFAULT 1,
 CHECK(verified_by IS NULL OR (verified_by<>created_by AND verified_by<>editor)),
 CHECK(verification_status!='verified' OR (verified_by IS NOT NULL AND verified_at IS NOT NULL AND expires_at>verified_at AND withdrawn_at IS NULL))
) STRICT;
CREATE UNIQUE INDEX primary_meeting ON meeting_points(community_id)
 WHERE is_primary=1 AND verification_status='verified';
CREATE TABLE meeting_point_reviews (
 id INTEGER PRIMARY KEY,
 point_id INTEGER NOT NULL REFERENCES meeting_points(id),
 reviewer INTEGER NOT NULL REFERENCES users(id),
 version INTEGER NOT NULL,
 decision TEXT NOT NULL CHECK(decision IN ('verified','changes','withdrawn')),
 note TEXT NOT NULL,
 created_at INTEGER NOT NULL DEFAULT (unixepoch()),
 UNIQUE(point_id,version)
) STRICT;
