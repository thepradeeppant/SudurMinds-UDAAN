import sqlite3

from flask import Blueprint

from .db import get_db

health = Blueprint("health", __name__)


@health.get("/api/health/live")
def live():
    return {"status": "ok"}


@health.get("/api/health/ready")
def readiness():
    from .operations import ready

    if not ready():
        return {"status": "unavailable"}, 503
    return {"status": "ok", "version": "1.0.0-rc.1"}


@health.get("/api/health")
def check_health():
    from flask import current_app

    from .operations import ready

    if current_app.config["RESTRICTED"] and not ready():
        return {"status": "unavailable", "database": "unavailable"}, 503
    headers = {"Cache-Control": "no-store"}
    try:
        # Touch the schema so corrupt database files cannot appear healthy.
        get_db().execute("SELECT count(*) FROM sqlite_schema").fetchone()
    except (OSError, sqlite3.Error):
        return {"status": "unavailable", "database": "unavailable"}, 503, headers
    return {"status": "ok", "database": "connected"}, 200, headers
