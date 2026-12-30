CREATE TABLE booking_requests (
 id TEXT PRIMARY KEY,
 reference TEXT NOT NULL UNIQUE,
 owner_id INTEGER NOT NULL REFERENCES users(id),
 kind TEXT NOT NULL CHECK(kind IN ('saved','group')),
 itinerary_id INTEGER REFERENCES itineraries(id) ON DELETE SET NULL,
 private_data TEXT NOT NULL CHECK(json_valid(private_data)),
 budget INTEGER NOT NULL CHECK(budget>=0),
 version INTEGER NOT NULL DEFAULT 1 CHECK(version>0),
 created_at INTEGER NOT NULL,
 updated_at INTEGER NOT NULL,
 closed_at INTEGER
) STRICT;
CREATE INDEX requests_by_owner ON booking_requests(owner_id,updated_at);

CREATE TABLE request_parts (
 id TEXT PRIMARY KEY,
 request_id TEXT NOT NULL REFERENCES booking_requests ON DELETE CASCADE,
 community_id INTEGER NOT NULL REFERENCES communities,
 community TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('submitted','under_review','awaiting_quote','quoted',
 'revision_requested','awaiting_allocation','expired','declined','cancelled')),
 revision INTEGER NOT NULL DEFAULT 1 CHECK(revision>0),
 version INTEGER NOT NULL DEFAULT 1 CHECK(version>0),
 first_response INTEGER,
 response_due INTEGER NOT NULL,
 resolution_due INTEGER NOT NULL,
 UNIQUE(request_id,community_id)
) STRICT;
CREATE INDEX local_requests ON request_parts(community_id,status);

CREATE TABLE request_revisions (
 id TEXT PRIMARY KEY,
 part_id TEXT NOT NULL REFERENCES request_parts ON DELETE CASCADE,
 version INTEGER NOT NULL CHECK(version>0),
 terms TEXT NOT NULL CHECK(json_valid(terms)),
 created_at INTEGER NOT NULL,
 UNIQUE(part_id,version)
) STRICT;
CREATE TABLE request_items (
 revision_id TEXT NOT NULL REFERENCES request_revisions ON DELETE CASCADE,
 position INTEGER NOT NULL CHECK(position>=0),
 listing_id INTEGER REFERENCES listings,
 quantity INTEGER NOT NULL CHECK(quantity>0),
 unit TEXT NOT NULL,
 price INTEGER CHECK(price>=0),
 snapshot TEXT NOT NULL CHECK(json_valid(snapshot)),
 PRIMARY KEY(revision_id,position)
) STRICT;
CREATE TABLE request_quotes (
 id TEXT PRIMARY KEY,
 part_id TEXT NOT NULL REFERENCES request_parts ON DELETE CASCADE,
 revision INTEGER NOT NULL,
 version INTEGER NOT NULL CHECK(version>0),
 author INTEGER NOT NULL REFERENCES users,
 terms TEXT NOT NULL CHECK(json_valid(terms)),
 total INTEGER NOT NULL CHECK(total>=0),
 created_at INTEGER NOT NULL,
 expires_at INTEGER NOT NULL CHECK(expires_at>created_at),
 result TEXT NOT NULL CHECK(result IN ('open','superseded','accepted','rejected','expired','cancelled')),
 decided_at INTEGER,
 UNIQUE(part_id,version),
 FOREIGN KEY(part_id,revision) REFERENCES request_revisions(part_id,version) ON DELETE CASCADE
) STRICT;
CREATE UNIQUE INDEX one_open_quote ON request_quotes(part_id) WHERE result='open';
CREATE TABLE quote_items (
 quote_id TEXT NOT NULL REFERENCES request_quotes ON DELETE CASCADE,
 position INTEGER NOT NULL CHECK(position>=0),
 quantity INTEGER NOT NULL CHECK(quantity>=0),
 price INTEGER NOT NULL CHECK(price>=0),
 snapshot TEXT NOT NULL CHECK(json_valid(snapshot)),
 PRIMARY KEY(quote_id,position)
) STRICT;
CREATE TABLE request_events (
 id INTEGER PRIMARY KEY,
 part_id TEXT NOT NULL REFERENCES request_parts ON DELETE CASCADE,
 actor_id INTEGER REFERENCES users,
 role TEXT NOT NULL CHECK(role IN ('traveller','coordinator','system')),
 revision INTEGER NOT NULL,
 event TEXT NOT NULL,
 note TEXT NOT NULL,
 created_at INTEGER NOT NULL
) STRICT;
CREATE INDEX part_events ON request_events(part_id,id);
CREATE TABLE request_comments (
 id TEXT PRIMARY KEY,
 part_id TEXT NOT NULL REFERENCES request_parts ON DELETE CASCADE,
 author INTEGER NOT NULL REFERENCES users,
 role TEXT NOT NULL CHECK(role IN ('traveller','coordinator')),
 body TEXT NOT NULL CHECK(length(body) BETWEEN 1 AND 1000),
 created_at INTEGER NOT NULL
) STRICT;
CREATE TABLE notifications (
 id TEXT PRIMARY KEY,
 recipient INTEGER NOT NULL REFERENCES users,
 event_id INTEGER NOT NULL REFERENCES request_events ON DELETE CASCADE,
 audience TEXT NOT NULL CHECK(audience IN ('traveller','coordinator')),
 read_at INTEGER,
 UNIQUE(recipient,event_id,audience)
) STRICT;
CREATE INDEX my_notifications ON notifications(recipient,read_at);
CREATE TABLE request_operations (
 actor_id INTEGER NOT NULL REFERENCES users,
 operation_key TEXT NOT NULL,
 payload_hash TEXT NOT NULL,
 request_id TEXT REFERENCES booking_requests ON DELETE CASCADE,
 response TEXT NOT NULL CHECK(json_valid(response)),
 created_at INTEGER NOT NULL,
 PRIMARY KEY(actor_id,operation_key)
) STRICT;
