CREATE TABLE audit_events (
    id INTEGER PRIMARY KEY,
    actor_id INTEGER REFERENCES users(id),
    community_id INTEGER REFERENCES communities(id),
    action TEXT NOT NULL,
    target TEXT,
    outcome TEXT NOT NULL CHECK(outcome IN ('success','denied')),
    reason TEXT,
    created_at INTEGER NOT NULL DEFAULT (unixepoch())
) STRICT;
CREATE INDEX audit_scope ON audit_events(community_id,created_at);

CREATE TABLE auth_attempts (
    id INTEGER PRIMARY KEY,
    bucket TEXT NOT NULL,
    created_at INTEGER NOT NULL DEFAULT (unixepoch())
) STRICT;
CREATE INDEX recent_attempts ON auth_attempts(bucket,created_at);
