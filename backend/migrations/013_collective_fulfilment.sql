CREATE TABLE allocation_policies (
 id TEXT PRIMARY KEY, community_id INTEGER NOT NULL REFERENCES communities,
 version INTEGER NOT NULL CHECK(version>0), author INTEGER NOT NULL REFERENCES users,
 state TEXT NOT NULL CHECK(state IN ('pending','approved','rejected','replaced')),
 rules TEXT NOT NULL CHECK(json_valid(rules)), created_at INTEGER NOT NULL DEFAULT(unixepoch()),
 UNIQUE(community_id,version)
) STRICT;
CREATE UNIQUE INDEX current_policy ON allocation_policies(community_id) WHERE state='approved';
CREATE UNIQUE INDEX proposed_policy ON allocation_policies(community_id) WHERE state='pending';
CREATE TABLE policy_reviews (
 policy_id TEXT PRIMARY KEY REFERENCES allocation_policies,
 reviewer INTEGER NOT NULL REFERENCES users, decision TEXT NOT NULL CHECK(decision IN ('approved','rejected')),
 created_at INTEGER NOT NULL DEFAULT(unixepoch())
) STRICT;
CREATE TABLE offering_specifications (
 id TEXT PRIMARY KEY, community_id INTEGER NOT NULL REFERENCES communities,
 name TEXT NOT NULL, category TEXT NOT NULL, unit TEXT NOT NULL,
 attributes TEXT NOT NULL CHECK(json_valid(attributes)),
 author INTEGER NOT NULL REFERENCES users, reviewer INTEGER REFERENCES users,
 state TEXT NOT NULL CHECK(state IN ('pending','approved','rejected')),
 version INTEGER NOT NULL DEFAULT 1, CHECK(reviewer IS NULL OR reviewer<>author),
 UNIQUE(community_id,name), UNIQUE(id,community_id)
) STRICT;
CREATE TABLE listing_specifications (
 listing_id INTEGER PRIMARY KEY REFERENCES listings,
 specification TEXT NOT NULL, community_id INTEGER NOT NULL,
 minimum INTEGER NOT NULL CHECK(minimum>0), increment INTEGER NOT NULL CHECK(increment>0),
 actor INTEGER NOT NULL REFERENCES users, revision INTEGER NOT NULL, pickup TEXT,
 FOREIGN KEY(specification,community_id) REFERENCES offering_specifications(id,community_id)
) STRICT;
CREATE TABLE request_item_matches (
 part_id TEXT NOT NULL, revision INTEGER NOT NULL, position INTEGER NOT NULL CHECK(position>=0),
 specification TEXT NOT NULL REFERENCES offering_specifications, actor INTEGER NOT NULL REFERENCES users,
 created_at INTEGER NOT NULL DEFAULT(unixepoch()),
 FOREIGN KEY(part_id,revision) REFERENCES request_revisions(part_id,version) ON DELETE CASCADE,
 PRIMARY KEY(part_id,revision,position)
) STRICT;
CREATE TABLE provider_participation (
 provider_id INTEGER PRIMARY KEY REFERENCES providers,
 enabled INTEGER NOT NULL CHECK(enabled IN (0,1)), version INTEGER NOT NULL DEFAULT 1,
 actor INTEGER NOT NULL REFERENCES users, updated_at INTEGER NOT NULL DEFAULT(unixepoch())
) STRICT;
CREATE TABLE participation_pauses (
 id INTEGER PRIMARY KEY, provider_id INTEGER NOT NULL REFERENCES providers,
 start_day TEXT NOT NULL, end_day TEXT CHECK(end_day>=start_day),
 actor INTEGER NOT NULL REFERENCES users, resumed_at INTEGER
) STRICT;
CREATE TABLE allocation_delegations (
 id INTEGER PRIMARY KEY, public_id TEXT NOT NULL UNIQUE, community_id INTEGER NOT NULL,
 provider_id INTEGER NOT NULL, membership_id INTEGER NOT NULL,
 delegate_role TEXT NOT NULL DEFAULT 'coordinator' CHECK(delegate_role='coordinator'),
 permission TEXT NOT NULL CHECK(permission='allocation'), consent_reference TEXT NOT NULL,
 granted_at INTEGER NOT NULL, expires_at INTEGER NOT NULL CHECK(expires_at>granted_at AND expires_at<=granted_at+31536000),
 revoked_at INTEGER, recorded_by INTEGER NOT NULL REFERENCES users,
 FOREIGN KEY(provider_id,community_id) REFERENCES providers(id,community_id),
 FOREIGN KEY(membership_id,community_id,delegate_role) REFERENCES memberships(id,community_id,role)
) STRICT;
CREATE UNIQUE INDEX one_allocation_grant ON allocation_delegations(provider_id,membership_id) WHERE revoked_at IS NULL;
CREATE TRIGGER stop_allocation_grant AFTER UPDATE OF status ON memberships WHEN NEW.status!='active'
BEGIN
 UPDATE allocation_delegations SET revoked_at=unixepoch() WHERE membership_id=NEW.id AND revoked_at IS NULL;
END;
CREATE TRIGGER stop_participation AFTER UPDATE ON providers WHEN NEW.consent_status!='granted' OR NEW.verification_status!='verified'
BEGIN
 UPDATE allocation_delegations SET revoked_at=unixepoch() WHERE provider_id=NEW.id AND revoked_at IS NULL;
 UPDATE provider_participation SET enabled=0,version=version+1 WHERE provider_id=NEW.id;
END;
CREATE TABLE rotation_entries (
 id INTEGER PRIMARY KEY, specification TEXT NOT NULL, community_id INTEGER NOT NULL,
 provider_id INTEGER NOT NULL, position INTEGER NOT NULL, last_turn INTEGER,
 FOREIGN KEY(provider_id,community_id) REFERENCES providers(id,community_id),
 FOREIGN KEY(specification,community_id) REFERENCES offering_specifications(id,community_id),
 UNIQUE(specification,provider_id)
) STRICT;
CREATE TABLE allocations (
 id TEXT PRIMARY KEY, part_id TEXT NOT NULL UNIQUE REFERENCES request_parts ON DELETE CASCADE,
 version INTEGER NOT NULL DEFAULT 0, state TEXT NOT NULL CHECK(state IN
 ('draft','proposed','shortage','unresolved','held','partially_held','reallocate','released','expired','committed','cancelled','review')),
 updated_at INTEGER NOT NULL DEFAULT(unixepoch())
) STRICT;
CREATE TABLE allocation_revisions (
 id TEXT PRIMARY KEY, allocation_id TEXT NOT NULL REFERENCES allocations ON DELETE CASCADE,
 version INTEGER NOT NULL, request_revision INTEGER NOT NULL, part_version INTEGER NOT NULL,
 actor INTEGER NOT NULL REFERENCES users, snapshot TEXT NOT NULL CHECK(json_valid(snapshot)),
 created_at INTEGER NOT NULL DEFAULT(unixepoch()), UNIQUE(allocation_id,version)
) STRICT;
CREATE TABLE allocation_assignments (
 id TEXT PRIMARY KEY, revision_id TEXT NOT NULL REFERENCES allocation_revisions ON DELETE CASCADE,
 position INTEGER NOT NULL CHECK(position>=0), listing_id INTEGER NOT NULL REFERENCES listings,
 provider_id INTEGER NOT NULL, community_id INTEGER NOT NULL, specification TEXT NOT NULL,
 quantity INTEGER NOT NULL CHECK(quantity>0), subtotal INTEGER NOT NULL CHECK(subtotal>=0),
 FOREIGN KEY(provider_id,community_id) REFERENCES providers(id,community_id),
 FOREIGN KEY(specification,community_id) REFERENCES offering_specifications(id,community_id),
 UNIQUE(revision_id,position,listing_id)
) STRICT;
CREATE TABLE rotation_events (
 id INTEGER PRIMARY KEY, entry_id INTEGER NOT NULL REFERENCES rotation_entries,
 assignment_id TEXT UNIQUE REFERENCES allocation_assignments ON DELETE SET NULL,
 occurred_at INTEGER NOT NULL DEFAULT(unixepoch())
) STRICT;
CREATE TABLE allocation_overrides (
 id TEXT PRIMARY KEY, allocation_id TEXT NOT NULL REFERENCES allocations ON DELETE CASCADE,
 version INTEGER NOT NULL, actor INTEGER NOT NULL REFERENCES users,
 reason TEXT NOT NULL, note TEXT NOT NULL, change TEXT NOT NULL CHECK(json_valid(change)),
 state TEXT NOT NULL CHECK(state IN ('pending','approved','rejected')),
 reviewer INTEGER REFERENCES users, created_at INTEGER NOT NULL DEFAULT(unixepoch()),
 CHECK(reviewer IS NULL OR reviewer<>actor)
) STRICT;
CREATE TABLE reservations (
 id TEXT PRIMARY KEY, assignment_id TEXT NOT NULL UNIQUE REFERENCES allocation_assignments ON DELETE CASCADE,
 allocation_id TEXT NOT NULL REFERENCES allocations ON DELETE CASCADE,
 listing_id INTEGER NOT NULL REFERENCES listings, resource_id INTEGER REFERENCES service_resources,
 start_at INTEGER NOT NULL, end_at INTEGER NOT NULL CHECK(end_at>start_at),
 units INTEGER NOT NULL CHECK(units>0), exclusive INTEGER NOT NULL CHECK(exclusive IN (0,1)),
 state TEXT NOT NULL CHECK(state IN ('held','committed','expired','released','declined')),
 expires_at INTEGER NOT NULL, cutoff INTEGER NOT NULL CHECK(expires_at<=cutoff),
 extended INTEGER NOT NULL DEFAULT 0 CHECK(extended IN (0,1)),
 created_at INTEGER NOT NULL DEFAULT(unixepoch())
) STRICT;
CREATE INDEX reserved_stock ON reservations(listing_id,state,expires_at);
CREATE INDEX reserved_slots ON reservations(resource_id,start_at,end_at);
CREATE INDEX local_reservations ON reservations(allocation_id,state);
CREATE TABLE allocation_events (
 id INTEGER PRIMARY KEY, allocation_id TEXT NOT NULL REFERENCES allocations ON DELETE CASCADE,
 version INTEGER NOT NULL, event TEXT NOT NULL, actor INTEGER REFERENCES users,
 authority TEXT, note TEXT NOT NULL, created_at INTEGER NOT NULL DEFAULT(unixepoch())
) STRICT;
CREATE INDEX allocation_timeline ON allocation_events(allocation_id,id);
