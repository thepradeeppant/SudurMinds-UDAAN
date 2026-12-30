import sqlite3
from contextlib import closing

import pytest
from backend.app.db import execute, get_db, uid
from backend.app.migrations import backup, current_version, upgrade, verify


def test_clean_and_repeat(app):
    with app.app_context():
        db = get_db()
        assert current_version(db) == 0
        assert upgrade() == 16
        before = list(db.iterdump())
        assert upgrade() == 16
        assert list(db.iterdump()) == before
        verify(db)
        with pytest.raises(sqlite3.IntegrityError):
            execute(
                "INSERT INTO memberships(public_id,user_id,community_id,role,status) VALUES(?,1,1,'provider','active')",
                uid(),
            )
        db.rollback()
        execute("UPDATE schema_migrations SET checksum='changed'")
        db.commit()
        with pytest.raises(ValueError, match="history"):
            upgrade()


@pytest.mark.parametrize("version", [2, 5, 9, 10, 11, 12, 13, 14, 15])
def test_snapshot_upgrade_restore_and_upgrade_again(app, version):
    with app.app_context():
        db = get_db()
        upgrade(version)
        with db:
            execute(
                "INSERT INTO users(public_id,display_name,email,password_hash) VALUES(?,'Fixture','test@example.invalid','disabled')",
                uid(),
            )
        saved = backup()
        snapshot = list(db.iterdump())
        upgrade()
        verify(db)
        assert execute("SELECT display_name FROM users").fetchone() == ("Fixture",)
        with closing(sqlite3.connect(saved)) as copy:
            verify(copy)
            copy.backup(db)
        assert current_version(db) == version
        assert list(db.iterdump()) == snapshot
        assert upgrade() == 16
        verify(db)


def test_no_seed_or_admin_defaults(app):
    with app.app_context():
        upgrade()
        assert execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0
    assert app.test_cli_runner().invoke(args=["seed-demo"]).exit_code != 0
    assert app.test_cli_runner().invoke(args=["cleanup-expired"]).exit_code == 0
