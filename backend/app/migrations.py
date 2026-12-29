import hashlib
import sqlite3
from contextlib import closing
from datetime import UTC, datetime

from flask import current_app

from .config import BACKEND
from .db import get_db


def scripts():
    for i, file in enumerate(sorted((BACKEND / "migrations").glob("*.sql")), 1):
        if not file.name.startswith(f"{i:03}_"):
            raise ValueError("Migration numbering is not sequential")
        sql = file.read_text(encoding="utf8")
        yield file.name, hashlib.sha256(sql.encode()).hexdigest(), sql


def verify(db):
    if (
        db.execute("PRAGMA integrity_check").fetchone()[0] != "ok"
        or db.execute("PRAGMA foreign_key_check").fetchone()
    ):
        raise ValueError("Database integrity check failed")


def current_version(db):
    names = {
        r[0]
        for r in db.execute(
            "SELECT name FROM sqlite_schema WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
    }
    if "schema_migrations" not in names:
        if names:
            raise ValueError(
                "Unexpected pre-existing schema. Review before continuing."
            )
        return 0
    history = [
        tuple(r)
        for r in db.execute("SELECT name,checksum FROM schema_migrations ORDER BY name")
    ]
    if [(n, h) for n, h, _ in scripts()][: len(history)] != history:
        raise ValueError("Migration history mismatch")
    return len(history)


def upgrade(target=None):
    db = get_db()
    migrations = list(scripts())
    with db:
        db.execute("BEGIN IMMEDIATE")
        version = current_version(db)
        if target is None:
            target = len(migrations)
        if not version <= target <= len(migrations):
            raise ValueError("Invalid upgrade target")
        db.execute("""CREATE TABLE IF NOT EXISTS schema_migrations (
            name TEXT PRIMARY KEY, checksum TEXT NOT NULL,
            applied_at INTEGER NOT NULL DEFAULT (unixepoch())) STRICT""")
        for name, checksum, sql in migrations[version:target]:
            # executescript commits pending work. Keep DDL and history atomic.
            statement = ""
            for line in sql.splitlines(keepends=True):
                statement += line
                if sqlite3.complete_statement(statement):
                    db.execute(statement)
                    statement = ""
            if statement.strip():
                raise ValueError(f"Incomplete migration {name}")
            db.execute(
                "INSERT INTO schema_migrations(name,checksum) VALUES (?,?)",
                (name, checksum),
            )
        verify(db)
    return target


def backup():
    db = get_db()
    verify(db)
    source = current_app.config["DATABASE"]
    folder = source.parent / "backups"
    folder.mkdir(mode=0o700, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    dest = folder / f"{source.stem}-{stamp}.sqlite3"
    dest.touch(mode=0o600, exist_ok=False)
    with closing(sqlite3.connect(dest)) as copy:
        db.backup(copy)
        verify(copy)
    return dest
