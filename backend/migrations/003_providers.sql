CREATE TABLE households (
    id INTEGER PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    community_id INTEGER NOT NULL REFERENCES communities(id),
    reference_label TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','inactive')),
    consent_reference TEXT NOT NULL,
    created_at INTEGER NOT NULL DEFAULT (unixepoch()),
    updated_at INTEGER NOT NULL DEFAULT (unixepoch()),
    UNIQUE(id,community_id)
) STRICT;

CREATE TABLE providers (
    id INTEGER PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    community_id INTEGER NOT NULL REFERENCES communities(id),
    owner_user_id INTEGER REFERENCES users(id),
    household_id INTEGER,
    display_name TEXT NOT NULL,
    participation_mode TEXT NOT NULL CHECK(participation_mode IN ('self','assisted')),
    verification_status TEXT NOT NULL DEFAULT 'pending'
        CHECK(verification_status IN ('pending','verified','rejected','suspended')),
    contact_reference TEXT,
    consent_status TEXT NOT NULL CHECK(consent_status IN ('granted','withdrawn')),
    consent_reference TEXT NOT NULL,
    verified_by INTEGER REFERENCES users(id),
    verified_at INTEGER,
    created_at INTEGER NOT NULL DEFAULT (unixepoch()),
    updated_at INTEGER NOT NULL DEFAULT (unixepoch()),
    FOREIGN KEY(household_id,community_id) REFERENCES households(id,community_id),
    CHECK(participation_mode='assisted' OR owner_user_id IS NOT NULL),
    CHECK(verified_by IS NULL OR verified_by<>owner_user_id),
    UNIQUE(id,community_id),
    UNIQUE(owner_user_id,community_id)
) STRICT;
