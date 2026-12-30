import sqlite3
from pathlib import Path
from uuid import uuid4

from flask import current_app, g


def get_db():
    if "db" not in g:
        path = current_app.config["DATABASE"]
        if current_app.testing:
            root = current_app.extensions["test_directory"].name
            if (
                path.resolve() != Path(root).resolve() / "testing.sqlite3"
                or path.is_symlink()
                or (path.exists() and path.stat().st_nlink > 1)
            ):
                raise ValueError("Database outside isolated test directory")
        if current_app.config["APP_ENV"] in ("development", "demo"):
            path.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(path, timeout=2)
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.execute("PRAGMA synchronous = FULL")
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        try:
            if db.in_transaction:
                db.rollback()
        finally:
            db.close()


def uid():
    return str(uuid4())


def execute(sql, *args):
    return get_db().execute(sql, args)


def rows(sql, *args):
    cursor = execute(sql, *args)
    fields = [col[0] for col in cursor.description]
    return [dict(zip(fields, row, strict=True)) for row in cursor]


def one(sql, *args):
    result = rows(sql, *args)
    return result[0] if result else None
