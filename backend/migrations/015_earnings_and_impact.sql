-- Immutable financial facts survive scheduled removal of the operational booking.
CREATE TABLE financial_delegations (
 id TEXT PRIMARY KEY, provider INTEGER NOT NULL REFERENCES providers, member INTEGER NOT NULL REFERENCES memberships,
 issuer INTEGER NOT NULL REFERENCES users, evidence TEXT NOT NULL, expires INTEGER NOT NULL, revoked INTEGER
) STRICT;
CREATE TABLE data_provenance (
 id TEXT PRIMARY KEY, origin TEXT NOT NULL CHECK(origin IN ('fictional','development','pilot')),
 source TEXT NOT NULL, approved INTEGER NOT NULL DEFAULT 0 CHECK(approved IN (0,1))
) STRICT;
CREATE TABLE earning_items (
 id TEXT PRIMARY KEY, item TEXT UNIQUE REFERENCES workflow_items ON DELETE SET NULL, assignment TEXT NOT NULL UNIQUE,
 part TEXT NOT NULL, reference TEXT NOT NULL, community INTEGER NOT NULL REFERENCES communities,
 provider INTEGER NOT NULL REFERENCES providers, household INTEGER REFERENCES households,
 organizer INTEGER NOT NULL REFERENCES users, kind TEXT NOT NULL, guests INTEGER NOT NULL,
 category TEXT NOT NULL, title TEXT NOT NULL, unit TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>0),
 quoted INTEGER NOT NULL, confirmed INTEGER NOT NULL, completed INTEGER NOT NULL CHECK(completed BETWEEN 0 AND confirmed),
 visit INTEGER NOT NULL, at INTEGER NOT NULL, provenance TEXT NOT NULL REFERENCES data_provenance,
 short INTEGER NOT NULL DEFAULT 0, collector INTEGER NOT NULL REFERENCES users
) STRICT;
CREATE INDEX earning_scope ON earning_items(community,part,provider);
CREATE TABLE financial_entries (
 id TEXT PRIMARY KEY, part TEXT NOT NULL, kind TEXT NOT NULL CHECK(kind IN ('payment','settlement','refund','reverse')),
 parent TEXT REFERENCES financial_entries ON DELETE CASCADE, actor INTEGER NOT NULL REFERENCES users,
 method TEXT NOT NULL, amount INTEGER NOT NULL CHECK(amount>0), at INTEGER NOT NULL, authority TEXT,
 reference_key TEXT NOT NULL UNIQUE
) STRICT;
CREATE INDEX finance_part ON financial_entries(part);
CREATE TABLE financial_allocations (
 entry TEXT NOT NULL REFERENCES financial_entries ON DELETE CASCADE, earning TEXT NOT NULL REFERENCES earning_items ON DELETE CASCADE,
 amount INTEGER NOT NULL CHECK(amount>0), PRIMARY KEY(entry,earning)
) STRICT;
CREATE INDEX finance_share ON financial_allocations(earning);
CREATE TABLE financial_verifications (
 entry TEXT PRIMARY KEY REFERENCES financial_entries ON DELETE CASCADE, actor INTEGER NOT NULL REFERENCES users,
 approved INTEGER NOT NULL CHECK(approved IN (0,1)), evidence TEXT NOT NULL, at INTEGER NOT NULL
) STRICT;
CREATE TABLE financial_evidence (
 entry TEXT PRIMARY KEY REFERENCES financial_entries ON DELETE CASCADE, reference TEXT NOT NULL, note TEXT NOT NULL
) STRICT;
CREATE TABLE financial_operations (
 actor INTEGER NOT NULL REFERENCES users, key TEXT NOT NULL, digest TEXT NOT NULL, response TEXT NOT NULL, at INTEGER NOT NULL,
 PRIMARY KEY(actor,key)
) STRICT;
CREATE TABLE financial_corrections (
 entry TEXT PRIMARY KEY REFERENCES financial_entries ON DELETE CASCADE, reason TEXT NOT NULL, original TEXT NOT NULL REFERENCES financial_entries ON DELETE CASCADE
) STRICT;
CREATE TABLE financial_disputes (
 id TEXT PRIMARY KEY, earning TEXT NOT NULL REFERENCES earning_items ON DELETE CASCADE, actor INTEGER NOT NULL REFERENCES users,
 reason TEXT NOT NULL, at INTEGER NOT NULL, resolver INTEGER REFERENCES users, outcome TEXT, resolved INTEGER
) STRICT;
CREATE UNIQUE INDEX one_finance_issue ON financial_disputes(earning) WHERE resolved IS NULL;
CREATE TABLE financial_events (
 id TEXT PRIMARY KEY, part TEXT NOT NULL, actor INTEGER REFERENCES users, action TEXT NOT NULL, at INTEGER NOT NULL,
 recipient INTEGER REFERENCES users, audience TEXT, read_at INTEGER, subject TEXT,
 attempts INTEGER DEFAULT 0, due INTEGER, sent INTEGER
) STRICT;
CREATE TABLE household_links (
 id TEXT PRIMARY KEY, provider INTEGER NOT NULL REFERENCES providers, household INTEGER NOT NULL REFERENCES households,
 actor INTEGER NOT NULL REFERENCES users, evidence TEXT NOT NULL, at INTEGER NOT NULL
) STRICT;
CREATE TABLE impact_publications (
 id TEXT PRIMARY KEY, community INTEGER NOT NULL REFERENCES communities, author INTEGER NOT NULL REFERENCES users,
 reviewer INTEGER REFERENCES users, state TEXT NOT NULL, period TEXT NOT NULL, content TEXT NOT NULL, at INTEGER NOT NULL
) STRICT;
CREATE TABLE report_exports (
 id TEXT PRIMARY KEY, community INTEGER NOT NULL REFERENCES communities, actor INTEGER NOT NULL REFERENCES users,
 first_day TEXT NOT NULL,last_day TEXT NOT NULL, format TEXT NOT NULL, at INTEGER NOT NULL
) STRICT;
CREATE TABLE pilot_import_reviews (
 id TEXT PRIMARY KEY, community INTEGER NOT NULL REFERENCES communities, provider INTEGER NOT NULL REFERENCES providers,
 author INTEGER NOT NULL REFERENCES users, origin TEXT NOT NULL, source TEXT NOT NULL, digest TEXT NOT NULL,
 state TEXT NOT NULL, summary TEXT NOT NULL, at INTEGER NOT NULL
) STRICT;
CREATE TABLE pilot_import_issues (
 batch TEXT NOT NULL REFERENCES pilot_import_reviews, line INTEGER NOT NULL, issue TEXT NOT NULL
) STRICT;
CREATE TABLE pilot_import_approvals (
 batch TEXT NOT NULL REFERENCES pilot_import_reviews, actor INTEGER NOT NULL REFERENCES users, decision TEXT NOT NULL,
 evidence TEXT NOT NULL, at INTEGER NOT NULL, PRIMARY KEY(batch,decision)
) STRICT;
