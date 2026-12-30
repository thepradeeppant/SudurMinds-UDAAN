import sqlite3
from contextlib import closing

import pytest
from backend.app import create_app
from backend.app.db import get_db


@pytest.mark.parametrize("mode", ["development", "demo", "staging", "production"])
def test_isolation(app, tmp_path, monkeypatch, mode):
    sentinel = tmp_path / f"{mode}.sqlite3"
    with closing(sqlite3.connect(sentinel)) as db, db:
        db.execute("CREATE TABLE sentinel(value)")
        db.execute("INSERT INTO sentinel VALUES (?)", (mode,))
    before = sentinel.read_bytes()

    monkeypatch.setenv("SQLITE_DATABASE_PATH", str(sentinel))
    with pytest.raises(ValueError, match="does not accept"):
        create_app()
    assert app.config["DATABASE"] != sentinel
    with app.app_context(), get_db() as db:
        db.execute("CREATE TABLE test_only(value)")
        db.execute("INSERT INTO test_only VALUES (1)")
    with app.app_context():
        assert get_db().execute("SELECT value FROM test_only").fetchone() == (1,)
    app.config["DATABASE"] = sentinel
    with app.app_context(), pytest.raises(ValueError, match="outside"):
        get_db()
    assert sentinel.read_bytes() == before


def test_connections_and_cleanup(app):
    other = create_app()
    assert app.config["DATABASE"] != other.config["DATABASE"]
    with app.app_context():
        db = get_db()
        assert db is get_db()
        assert db.execute("PRAGMA foreign_keys").fetchone() == (1,)
        db.execute("CREATE TABLE sample(value)")
        db.execute("INSERT INTO sample VALUES (1)")
    with pytest.raises(sqlite3.ProgrammingError):
        db.execute("SELECT 1")
    with app.app_context():
        assert get_db().execute("SELECT * FROM sample").fetchall() == []
    app.extensions["test_directory"].cleanup()
    other.extensions["test_directory"].cleanup()
    assert not app.config["DATABASE"].exists()


@pytest.mark.parametrize("mode", ["staging", "production"])
def test_fail_closed(monkeypatch, tmp_path, mode):
    monkeypatch.setenv("APP_ENV", mode)
    monkeypatch.setenv("FLASK_DEBUG", "0")
    monkeypatch.setenv("SECRET_KEY", "")
    monkeypatch.setenv("SQLITE_DATABASE_PATH", "")
    with pytest.raises(ValueError):
        create_app()
    import secrets
    monkeypatch.setenv("SECRET_KEY", secrets.token_urlsafe(32))
    monkeypatch.setenv("PUBLIC_ORIGIN", "https://"+mode+".example.invalid")
    monkeypatch.setenv("SQLITE_DATABASE_PATH", str(tmp_path / "development.sqlite3"))
    with pytest.raises(ValueError):
        create_app()
    monkeypatch.setenv("SQLITE_DATABASE_PATH", str(tmp_path / f"{mode}.sqlite3"))
    assert create_app().config["DATABASE"] == tmp_path.resolve() / f"{mode}.sqlite3"
    monkeypatch.setenv("FLASK_DEBUG", "1")
    with pytest.raises(ValueError):
        create_app()


def test_invalid_mode(monkeypatch):
    monkeypatch.setenv("APP_ENV", "unknown")
    with pytest.raises(ValueError):
        create_app()
