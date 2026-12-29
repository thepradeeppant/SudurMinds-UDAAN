CREATE TABLE delegations (
    id INTEGER PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    community_id INTEGER NOT NULL,
    provider_id INTEGER NOT NULL,
    membership_id INTEGER NOT NULL,
    delegate_role TEXT NOT NULL DEFAULT 'coordinator' CHECK(delegate_role='coordinator'),
    permission TEXT NOT NULL CHECK(permission IN ('profile','household')),
    consent_reference TEXT NOT NULL,
    granted_at INTEGER NOT NULL DEFAULT (unixepoch()),
    expires_at INTEGER NOT NULL,
    revoked_at INTEGER,
    recorded_by INTEGER NOT NULL REFERENCES users(id),
    FOREIGN KEY(provider_id,community_id) REFERENCES providers(id,community_id),
    FOREIGN KEY(membership_id,community_id,delegate_role)
        REFERENCES memberships(id,community_id,role),
    CHECK(expires_at>granted_at AND expires_at<=granted_at+31536000)
) STRICT;
CREATE INDEX delegate_lookup ON delegations(provider_id, membership_id);

CREATE TABLE invitations (
    id INTEGER PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    community_id INTEGER NOT NULL REFERENCES communities(id),
    role TEXT NOT NULL CHECK(role IN ('provider','coordinator')),
    recipient TEXT NOT NULL,
    token_hash TEXT NOT NULL UNIQUE,
    issued_by INTEGER NOT NULL REFERENCES users(id),
    nomination_reference TEXT,
    expires_at INTEGER NOT NULL,
    used_at INTEGER
) STRICT;

CREATE TABLE sessions (
    id INTEGER PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    token_hash TEXT NOT NULL UNIQUE,
    created_at INTEGER NOT NULL,
    last_seen INTEGER NOT NULL,
    expires_at INTEGER NOT NULL,
    revoked_at INTEGER
) STRICT;
CREATE INDEX user_sessions ON sessions(user_id);

CREATE TABLE recovery_codes (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    code_hash TEXT NOT NULL UNIQUE,
    used_at INTEGER
) STRICT;

CREATE TABLE recovery_requests (
    id INTEGER PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at INTEGER NOT NULL DEFAULT (unixepoch()),
    approved_by INTEGER REFERENCES users(id),
    evidence_reference TEXT,
    token_hash TEXT UNIQUE,
    expires_at INTEGER NOT NULL,
    used_at INTEGER
) STRICT;
