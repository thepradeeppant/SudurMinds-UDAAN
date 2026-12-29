import sqlite3

from flask import Blueprint

from .db import get_db

health = Blueprint("health", __name__)


@health.get("/api/health")
def check_health():
    headers = {"Cache-Control": "no-store"}
    try:
        # Touch the schema so corrupt database files cannot appear healthy.
        get_db().execute("SELECT count(*) FROM sqlite_schema").fetchone()
    except (OSError, sqlite3.Error):
        return {"status": "unavailable", "database": "unavailable"}, 503, headers
    return {"status": "ok", "database": "connected"}, 200, headers
