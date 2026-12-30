CREATE TABLE listing_planning_details (
 listing_id INTEGER PRIMARY KEY REFERENCES listings(id),
 occupancy INTEGER CHECK(occupancy BETWEEN 1 AND 100000),
 beneficiary TEXT NOT NULL CHECK(beneficiary IN ('local','external','unknown')),
 interest TEXT NOT NULL,
 dietary TEXT NOT NULL DEFAULT '',
 fixture TEXT UNIQUE
) STRICT;
CREATE TABLE itineraries (
 id INTEGER PRIMARY KEY,
 public_id TEXT NOT NULL UNIQUE,
 owner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 name TEXT NOT NULL CHECK(length(trim(name)) BETWEEN 1 AND 80),
 preferences TEXT NOT NULL CHECK(json_valid(preferences)),
 start_day TEXT NOT NULL,
 end_day TEXT NOT NULL CHECK(end_day>=start_day),
 snapshot TEXT NOT NULL CHECK(json_valid(snapshot)),
 version INTEGER NOT NULL DEFAULT 1 CHECK(version>0),
 created_at INTEGER NOT NULL,
 updated_at INTEGER NOT NULL,
 expires_at INTEGER NOT NULL CHECK(expires_at>created_at)
) STRICT;
CREATE INDEX itinerary_owner ON itineraries(owner_id,expires_at);
CREATE TABLE itinerary_items (
 itinerary_id INTEGER NOT NULL REFERENCES itineraries(id) ON DELETE CASCADE,
 position INTEGER NOT NULL CHECK(position>=0),
 listing_id INTEGER NOT NULL REFERENCES listings(id),
 day INTEGER NOT NULL CHECK(day BETWEEN 1 AND 3),
 start_min INTEGER NOT NULL CHECK(start_min BETWEEN 0 AND 1439),
 quantity INTEGER NOT NULL CHECK(quantity>0),
 locked INTEGER NOT NULL CHECK(locked IN (0,1)),
 PRIMARY KEY(itinerary_id,position)
) STRICT;
CREATE TABLE itinerary_expenses (
 itinerary_id INTEGER NOT NULL REFERENCES itineraries(id) ON DELETE CASCADE,
 kind TEXT NOT NULL CHECK(kind IN ('transport','park','tax','other','lodging')),
 amount INTEGER CHECK(amount>=0),
 PRIMARY KEY(itinerary_id,kind)
) STRICT;
