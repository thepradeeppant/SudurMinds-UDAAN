CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    email TEXT COLLATE NOCASE UNIQUE,
    phone TEXT UNIQUE,
    password_hash TEXT NOT NULL,
    preferred_language TEXT NOT NULL DEFAULT 'en' CHECK(preferred_language IN ('en','ne')),
    account_status TEXT NOT NULL DEFAULT 'active'
        CHECK(account_status IN ('pending','active','suspended','closed')),
    is_admin INTEGER NOT NULL DEFAULT 0 CHECK(is_admin IN (0,1)),
    email_verified_at INTEGER,
    phone_verified_at INTEGER,
    closed_at INTEGER,
    created_at INTEGER NOT NULL DEFAULT (unixepoch()),
    updated_at INTEGER NOT NULL DEFAULT (unixepoch()),
    CHECK(email IS NOT NULL OR phone IS NOT NULL OR account_status='closed')
) STRICT;
