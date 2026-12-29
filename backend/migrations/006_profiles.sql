-- One publication gate per public record. Evidence stays outside the database.
CREATE TABLE publication_permissions (
    id INTEGER PRIMARY KEY,
    public_id TEXT UNIQUE NOT NULL,
    community_id INTEGER NOT NULL REFERENCES communities(id),
    provider_id INTEGER,
    kind TEXT NOT NULL CHECK(kind IN ('community','provider','listing')),
    state TEXT NOT NULL DEFAULT 'draft' CHECK(state IN
      ('draft','pending','changes','published','unpublished','suspended','withdrawn','expired')),
    version INTEGER NOT NULL DEFAULT 1,
    editor INTEGER NOT NULL REFERENCES users(id),
    submitted_by INTEGER REFERENCES users(id),
    authority TEXT CHECK(json_valid(authority)),
    verified_at INTEGER,
    expires_at INTEGER,
    review_note TEXT,
    FOREIGN KEY(provider_id,community_id) REFERENCES providers(id,community_id),
    CHECK((kind='community')=(provider_id IS NULL)),
    CHECK(state!='published' OR (authority IS NOT NULL AND verified_at IS NOT NULL AND expires_at IS NOT NULL))
) STRICT;
CREATE INDEX publication_scope ON publication_permissions(community_id,state);
CREATE TABLE community_profiles (
    id INTEGER PRIMARY KEY REFERENCES publication_permissions(id),
    community_id INTEGER UNIQUE NOT NULL REFERENCES communities(id),
    content TEXT NOT NULL CHECK(json_valid(content))
) STRICT;
CREATE TABLE provider_profiles (
    id INTEGER PRIMARY KEY REFERENCES publication_permissions(id),
    provider_id INTEGER UNIQUE NOT NULL REFERENCES providers(id),
    content TEXT NOT NULL CHECK(json_valid(content))
) STRICT;
CREATE TABLE media_assets (
    id INTEGER PRIMARY KEY,
    public_id TEXT UNIQUE NOT NULL,
    community_id INTEGER NOT NULL REFERENCES communities(id),
    filename TEXT UNIQUE NOT NULL,
    rights_reference TEXT NOT NULL,
    expires_at INTEGER NOT NULL,
    revoked_at INTEGER
) STRICT;
