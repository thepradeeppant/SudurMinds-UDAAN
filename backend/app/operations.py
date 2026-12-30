"""Read-only release probes. Never initialize a missing database from HTTP."""

import sqlite3
from contextlib import closing
from pathlib import Path

from flask import current_app

from .migrations import current_version, scripts


def ready():
    path = Path(current_app.config["DATABASE"])
    if not path.is_file():
        return False
    try:
        with closing(
            sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=1)
        ) as db:
            if current_version(db) != len(list(scripts())):
                return False
            if (
                current_app.config["RESTRICTED"]
                and db.execute("""
                SELECT EXISTS(SELECT 1 FROM places WHERE verification_status='demo')
                    OR EXISTS(SELECT 1 FROM data_provenance WHERE origin!='pilot')
                    OR EXISTS(SELECT 1 FROM listing_planning_details WHERE fixture IS NOT NULL)
                    OR EXISTS(SELECT 1 FROM providers WHERE consent_reference IN ('demo','fictional'))
                    OR EXISTS(SELECT 1 FROM regional_destinations)""").fetchone()[0]
            ):
                return False
            return bool(
                db.execute(
                    "SELECT 1 FROM sqlite_schema WHERE type='table' AND name='users'"
                ).fetchone()
            )
    except (OSError, sqlite3.Error, ValueError):
        return False


def alarms(failures, usage, age_hours):
    alerts = []
    if failures >= 3:
        alerts.append("readiness")
    if usage >= 80:
        alerts.append("disk-critical" if usage >= 90 else "disk-warning")
    if age_hours > 26:
        alerts.append("backup-overdue")
    return alerts


def probe():
    from shutil import disk_usage
    from time import sleep, time

    path = current_app.config["DATABASE"]
    volume = disk_usage(path.parent)
    usage = round(100 * volume.used / volume.total, 2)
    latest = max(
        (
            p.stat().st_mtime
            for p in (path.parent / "backups").glob(path.stem + "-*.sqlite3")
            if p.stat().st_size
        ),
        default=None,
    )
    age = (time() - latest) / 3600 if latest else None
    failed = 0
    for i in range(3):
        if ready():
            failed = 0
            break
        failed += 1
        if i < 2:
            sleep(1)
    return {
        "database_ready": not failed,
        "disk_percent": usage,
        "backup_age_hours": round(age, 2) if age is not None else None,
        "alerts": alarms(failed, usage, age if age is not None else 27),
    }
