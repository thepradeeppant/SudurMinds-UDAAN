CREATE TABLE communities (
    id INTEGER PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    name_en TEXT NOT NULL,
    name_ne TEXT NOT NULL,
    district TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','inactive')),
    created_at INTEGER NOT NULL DEFAULT (unixepoch()),
    updated_at INTEGER NOT NULL DEFAULT (unixepoch())
) STRICT;

CREATE TABLE memberships (
    id INTEGER PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    community_id INTEGER NOT NULL REFERENCES communities(id),
    role TEXT NOT NULL CHECK(role IN ('provider','coordinator')),
    status TEXT NOT NULL CHECK(status IN ('pending','active','suspended','revoked')),
    approved_by INTEGER REFERENCES users(id),
    approved_at INTEGER,
    revoked_at INTEGER,
    nomination_reference TEXT,
    created_at INTEGER NOT NULL DEFAULT (unixepoch()),
    UNIQUE(id,community_id,role),
    CHECK(approved_by IS NULL OR approved_by<>user_id)
) STRICT;
CREATE UNIQUE INDEX current_memberships ON memberships(user_id,community_id,role)
    WHERE status!='revoked';
