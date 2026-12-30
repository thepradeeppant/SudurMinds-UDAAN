-- One current workflow per community part. Previous cycles remain in the event history.
CREATE TABLE booking_workflows (
 part_id TEXT PRIMARY KEY REFERENCES request_parts ON DELETE CASCADE,
 allocation_id TEXT UNIQUE NOT NULL REFERENCES allocations ON DELETE CASCADE,
 revision INTEGER NOT NULL, version INTEGER NOT NULL DEFAULT 1, cycle INTEGER NOT NULL DEFAULT 1,
 state TEXT NOT NULL CHECK(state IN ('responses','reallocate','shortage','verification','consent','confirmed',
 'reconfirm','progress','partial','completed','cancelled','no_show','disputed','suspended','expired','revised')),
 deadline INTEGER NOT NULL, consent_due INTEGER, confirmed_at INTEGER, starts INTEGER NOT NULL,
 terms_hash TEXT NOT NULL, prior TEXT, updated INTEGER NOT NULL
) STRICT;
CREATE TABLE workflow_items (
 id TEXT PRIMARY KEY REFERENCES reservations ON DELETE CASCADE,
 part_id TEXT NOT NULL REFERENCES booking_workflows ON DELETE CASCADE,
 cycle INTEGER NOT NULL, position INTEGER NOT NULL, provider_id INTEGER NOT NULL REFERENCES providers,
 title TEXT NOT NULL, category TEXT NOT NULL, unit TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>0),
 amount INTEGER NOT NULL CHECK(amount>=0), actual INTEGER CHECK(actual BETWEEN 0 AND quantity),
 state TEXT NOT NULL CHECK(state IN ('offered','accepted','declined','expired','released','ready','delivered','completed','no_show','cancelled')),
 delivered_at INTEGER, completed_at INTEGER, UNIQUE(part_id,cycle,id)
) STRICT;
CREATE INDEX work_provider ON workflow_items(provider_id,state);
CREATE TABLE provider_responses (
 item_id TEXT PRIMARY KEY REFERENCES workflow_items ON DELETE CASCADE,
 actor INTEGER NOT NULL REFERENCES users, accepted INTEGER NOT NULL CHECK(accepted IN (0,1)),
 reason TEXT NOT NULL, version INTEGER NOT NULL, recorded INTEGER NOT NULL
) STRICT;
CREATE TABLE assisted_response_evidence (
 item_id TEXT PRIMARY KEY REFERENCES provider_responses ON DELETE CASCADE,
 authority TEXT NOT NULL, method TEXT NOT NULL CHECK(method IN ('phone','person')),
 reference TEXT NOT NULL, responded INTEGER NOT NULL, note TEXT NOT NULL
) STRICT;
CREATE TABLE coordinator_verifications (
 id TEXT PRIMARY KEY, part_id TEXT NOT NULL REFERENCES booking_workflows ON DELETE CASCADE,
 version INTEGER NOT NULL, actor INTEGER NOT NULL REFERENCES users, digest TEXT NOT NULL,
 verified_at INTEGER NOT NULL, UNIQUE(part_id,version)
) STRICT;
CREATE TABLE booking_rule_snapshots (
 verification TEXT PRIMARY KEY REFERENCES coordinator_verifications ON DELETE CASCADE,
 content TEXT NOT NULL CHECK(json_valid(content))
) STRICT;
CREATE TABLE booking_consents (
 verification TEXT PRIMARY KEY REFERENCES coordinator_verifications ON DELETE CASCADE,
 actor INTEGER NOT NULL REFERENCES users, accepted_at INTEGER NOT NULL, version INTEGER NOT NULL
) STRICT;
CREATE TABLE reconfirmations (
 part_id TEXT NOT NULL REFERENCES booking_workflows ON DELETE CASCADE,
 cycle INTEGER NOT NULL, actor INTEGER NOT NULL REFERENCES users, at INTEGER NOT NULL, PRIMARY KEY(part_id,cycle)
) STRICT;
CREATE TABLE fulfilment_events (
 id INTEGER PRIMARY KEY, item_id TEXT NOT NULL REFERENCES workflow_items ON DELETE CASCADE,
 actor INTEGER NOT NULL REFERENCES users, event TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>=0),
 evidence TEXT NOT NULL, at INTEGER NOT NULL
) STRICT;
CREATE TABLE pickup_tokens (
 id TEXT PRIMARY KEY, part_id TEXT NOT NULL REFERENCES booking_workflows ON DELETE CASCADE,
 version INTEGER NOT NULL, digest TEXT NOT NULL, expires INTEGER NOT NULL,
 attempts INTEGER NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 5), used INTEGER
) STRICT;
CREATE UNIQUE INDEX pickup_active ON pickup_tokens(part_id) WHERE used IS NULL;
CREATE TABLE pickup_lines (
 token TEXT NOT NULL REFERENCES pickup_tokens ON DELETE CASCADE,
 item_id TEXT NOT NULL REFERENCES workflow_items ON DELETE CASCADE,
 quantity INTEGER NOT NULL CHECK(quantity>0), PRIMARY KEY(token,item_id)
) STRICT;
CREATE TABLE inventory_movements (
 item_id TEXT PRIMARY KEY REFERENCES workflow_items ON DELETE CASCADE,
 quantity INTEGER NOT NULL CHECK(quantity>0), actor INTEGER NOT NULL REFERENCES users, at INTEGER NOT NULL
) STRICT;
CREATE TABLE booking_disputes (
 id TEXT PRIMARY KEY, item_id TEXT NOT NULL REFERENCES workflow_items ON DELETE CASCADE,
 reporter INTEGER NOT NULL REFERENCES users, reason TEXT NOT NULL, opened INTEGER NOT NULL,
 escalated INTEGER NOT NULL CHECK(escalated IN (0,1)), resolver INTEGER REFERENCES users,
 outcome TEXT, resolved INTEGER, CHECK(reporter<>resolver)
) STRICT;
CREATE UNIQUE INDEX active_issue ON booking_disputes(item_id) WHERE resolved IS NULL;
CREATE TABLE workflow_events (
 id INTEGER PRIMARY KEY, part_id TEXT NOT NULL REFERENCES booking_workflows ON DELETE CASCADE,
 version INTEGER NOT NULL, event TEXT NOT NULL, actor INTEGER REFERENCES users, item_id TEXT REFERENCES workflow_items ON DELETE CASCADE,
 authority TEXT, note TEXT NOT NULL, at INTEGER NOT NULL, UNIQUE(part_id,version)
) STRICT;
CREATE TABLE workflow_notifications (
 id TEXT PRIMARY KEY, event_id INTEGER NOT NULL REFERENCES workflow_events ON DELETE CASCADE,
 recipient INTEGER NOT NULL REFERENCES users, audience TEXT NOT NULL CHECK(audience IN ('provider','coordinator','traveller')),
 target TEXT NOT NULL, read_at INTEGER, UNIQUE(event_id,recipient,audience,target)
) STRICT;
CREATE INDEX workflow_recipient ON workflow_notifications(recipient,event_id);
CREATE TABLE notification_deliveries (
 id TEXT PRIMARY KEY, notice TEXT NOT NULL REFERENCES workflow_notifications ON DELETE CASCADE,
 channel TEXT NOT NULL CHECK(channel IN ('sms','email')), state TEXT NOT NULL CHECK(state IN ('pending','sent','failed','suppressed')),
 attempts INTEGER NOT NULL DEFAULT 0, due INTEGER NOT NULL, sent INTEGER, UNIQUE(notice,channel)
) STRICT;
CREATE TABLE visitor_feedback (
 id TEXT PRIMARY KEY, part_id TEXT NOT NULL REFERENCES booking_workflows ON DELETE CASCADE,
 cycle INTEGER NOT NULL, position INTEGER NOT NULL CHECK(position>=-1), author INTEGER NOT NULL REFERENCES users,
 score INTEGER NOT NULL CHECK(score BETWEEN 1 AND 5), comment TEXT NOT NULL, tags TEXT NOT NULL CHECK(json_valid(tags)),
 state TEXT NOT NULL CHECK(state IN ('private','pending','approved','hidden','rejected','withdrawn')),
 version INTEGER NOT NULL, created INTEGER NOT NULL, UNIQUE(part_id,cycle,position)
) STRICT;
CREATE TABLE feedback_moderation (
 id INTEGER PRIMARY KEY, feedback TEXT NOT NULL REFERENCES visitor_feedback ON DELETE CASCADE,
 reviewer INTEGER NOT NULL REFERENCES users, decision TEXT NOT NULL, reason TEXT NOT NULL, at INTEGER NOT NULL
) STRICT;
