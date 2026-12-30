import sqlite3
from contextlib import closing
from time import perf_counter

from backend.app.db import get_db
from backend.app.migrations import backup, current_version, upgrade, verify
from backend.app.operations import probe
from test_regional_routes import load_region


def counts(db):
    tables = [
        row[0]
        for row in db.execute(
            "SELECT name FROM sqlite_schema WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
    ]
    assert all(name.isidentifier() for name in tables)
    return {
        table: db.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0]
        for table in tables
    }


def test_restore(trip, tmp_path):
    app = trip[0].app
    load_region(app)
    db = get_db()
    before = counts(db)
    assert before["regional_destinations"] == 122
    assert db.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
    with db:
        db.execute(
            "INSERT INTO users(public_id,display_name,email,password_hash) VALUES('drill','drill','restore@example.invalid','disabled')"
        )
    before = counts(db)
    start = perf_counter()
    saved = backup()
    duration = perf_counter() - start
    assert "backup-overdue" not in probe()["alerts"]
    start = perf_counter()
    with (
        closing(sqlite3.connect(saved.as_uri() + "?mode=ro", uri=True)) as old,
        closing(sqlite3.connect(tmp_path / "restore.sqlite3")) as restored,
    ):
        old.backup(restored)
        verify(restored)
        assert current_version(restored) == 16 and counts(restored) == before
        assert (
            restored.execute(
                "SELECT sum(completed) FROM earning_items WHERE part='DEMO-20'"
            ).fetchone()[0]
            == 1900000
        )
        for table in before:
            query = f'SELECT * FROM "{table}"'
            assert sorted(db.execute(query), key=repr) == sorted(
                restored.execute(query), key=repr
            )
    elapsed = perf_counter() - start
    print(
        "backup and verified restore ms",
        round(duration * 1000),
        round(elapsed * 1000),
        "bytes",
        saved.stat().st_size,
        "tables",
        len(before),
        "rows",
        sum(before.values()),
        {
            k: before[k]
            for k in (
                "users",
                "places",
                "communities",
                "providers",
                "listings",
                "earning_items",
                "financial_entries",
            )
        },
    )
    assert elapsed < 14400


def test_rollback(app, tmp_path):
    with app.app_context():
        upgrade(15)
        db = get_db()
        with db:
            db.execute(
                "INSERT INTO users(public_id,display_name,email,password_hash) VALUES('check','fixture','fixture@example.invalid','disabled')"
            )
        saved = backup()
        before = counts(db)
        upgrade()
        start = perf_counter()
        with (
            closing(sqlite3.connect(saved)) as old,
            closing(sqlite3.connect(tmp_path / "rollback.sqlite3")) as recovered,
        ):
            old.backup(recovered)
            verify(recovered)
            assert current_version(recovered) == 15 and counts(recovered) == before
        print("rollback ms", round(1000 * (perf_counter() - start)))
        assert current_version(db) == 16
