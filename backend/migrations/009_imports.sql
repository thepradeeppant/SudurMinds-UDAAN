CREATE TABLE import_batches (
    id INTEGER PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    community_id INTEGER NOT NULL REFERENCES communities(id),
    source TEXT NOT NULL,
    actor INTEGER NOT NULL REFERENCES users(id),
    created_at INTEGER NOT NULL DEFAULT (unixepoch())
) STRICT;
CREATE TABLE import_records (
    batch_id INTEGER NOT NULL REFERENCES import_batches(id),
    provider_id INTEGER NOT NULL REFERENCES providers(id),
    source TEXT NOT NULL,
    external_id TEXT NOT NULL,
    listing_id INTEGER UNIQUE NOT NULL REFERENCES listings(id),
    verified_on TEXT NOT NULL,
    consent TEXT NOT NULL CHECK(consent IN ('pending','granted')),
    PRIMARY KEY(provider_id,source,external_id)
) STRICT;
