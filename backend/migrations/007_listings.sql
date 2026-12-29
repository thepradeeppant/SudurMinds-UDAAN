CREATE TABLE listings (
    id INTEGER PRIMARY KEY REFERENCES publication_permissions(id),
    provider_id INTEGER NOT NULL REFERENCES providers(id),
    category TEXT NOT NULL CHECK(category IN ('meal','stay','guide','culture','farm','workshop','product')),
    price INTEGER NOT NULL CHECK(price>=0),
    free INTEGER NOT NULL CHECK(free IN (0,1) AND free=(price=0)),
    unit TEXT NOT NULL,
    minimum INTEGER NOT NULL CHECK(minimum>0),
    capacity INTEGER NOT NULL CHECK(capacity>=minimum),
    duration INTEGER NOT NULL CHECK(duration>=0),
    notice INTEGER NOT NULL CHECK(notice>=0),
    preparation INTEGER NOT NULL CHECK(preparation>=0),
    content TEXT NOT NULL CHECK(json_valid(content))
) STRICT;
CREATE INDEX listing_owner ON listings(provider_id);
CREATE TABLE listing_revisions (
    id INTEGER PRIMARY KEY,
    listing_id INTEGER NOT NULL REFERENCES listings(id),
    version INTEGER NOT NULL,
    editor INTEGER NOT NULL REFERENCES users(id),
    snapshot TEXT NOT NULL CHECK(json_valid(snapshot)),
    created_at INTEGER NOT NULL DEFAULT (unixepoch()),
    UNIQUE(listing_id,version)
) STRICT;
CREATE TABLE listing_reviews (
    id INTEGER PRIMARY KEY,
    publication_id INTEGER NOT NULL REFERENCES publication_permissions(id),
    version INTEGER NOT NULL,
    reviewer INTEGER NOT NULL REFERENCES users(id),
    decision TEXT NOT NULL,
    evidence TEXT,
    note TEXT,
    created_at INTEGER NOT NULL DEFAULT (unixepoch())
) STRICT;
CREATE TABLE marketplace_delegations (
    id INTEGER PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    community_id INTEGER NOT NULL,
    provider_id INTEGER NOT NULL,
    membership_id INTEGER NOT NULL,
    delegate_role TEXT NOT NULL DEFAULT 'coordinator' CHECK(delegate_role='coordinator'),
    permission TEXT NOT NULL CHECK(permission IN ('listing','inventory')),
    consent_reference TEXT NOT NULL,
    granted_at INTEGER NOT NULL,
    expires_at INTEGER NOT NULL CHECK(expires_at>granted_at AND expires_at<=granted_at+31536000),
    revoked_at INTEGER,
    recorded_by INTEGER NOT NULL REFERENCES users(id),
    FOREIGN KEY(provider_id,community_id) REFERENCES providers(id,community_id),
    FOREIGN KEY(membership_id,community_id,delegate_role) REFERENCES memberships(id,community_id,role)
) STRICT;
CREATE UNIQUE INDEX active_marketplace_grant ON marketplace_delegations(provider_id,membership_id,permission)
    WHERE revoked_at IS NULL;
CREATE TRIGGER end_membership_grants AFTER UPDATE OF status ON memberships WHEN NEW.status!='active'
BEGIN
    UPDATE marketplace_delegations SET revoked_at=unixepoch() WHERE membership_id=NEW.id AND revoked_at IS NULL;
END;
CREATE TRIGGER end_provider_grants AFTER UPDATE ON providers WHEN NEW.verification_status!='verified' OR NEW.consent_status!='granted'
BEGIN
    UPDATE marketplace_delegations SET revoked_at=unixepoch() WHERE provider_id=NEW.id AND revoked_at IS NULL;
    UPDATE publication_permissions SET state='suspended',version=version+1
        WHERE provider_id=NEW.id AND state IN ('published','pending');
END;
ALTER TABLE audit_events ADD COLUMN provider_id INTEGER REFERENCES providers(id);
ALTER TABLE audit_events ADD COLUMN authority TEXT;
