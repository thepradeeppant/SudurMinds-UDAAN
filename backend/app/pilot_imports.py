"""Restricted rehearsal. Preview only retains redacted findings and a digest."""

import json
import re
import sqlite3

from flask import abort, g
from werkzeug.exceptions import HTTPException

from . import publication as pub
from .availability import calendar, day, local_now
from .db import execute, one, uid
from .idempotency import fingerprint
from .imports import preview
from .marketplace import save
from .permissions import coordinator, lookup
from .provenance import rehearsal
from .security import now
from .validation import fields, text


def draft(p, auth, records, source, extra):
    from .meeting_points import FIELDS, values
    from .routes.meeting_points import COLUMNS

    if not isinstance(extra, dict) or extra.keys() - {
        "schedule",
        "stock",
        "community",
        "provider",
        "point",
    }:
        abort(400)
    cid = p["community_id"]
    if extra.get("point"):
        data = extra["point"]
        if not isinstance(data, dict) or set(data) != set(FIELDS):
            abort(400)
        original = g.data
        try:
            g.data = data
            if one(
                "SELECT 1 FROM meeting_points WHERE community_id=? AND name_en=?",
                cid,
                text("name_en"),
            ):
                abort(409)
            execute(
                f"INSERT INTO meeting_points(public_id,community_id,created_by,editor,{','.join(COLUMNS)}) VALUES(?,?,?,?,{','.join('?' for _ in COLUMNS)})",
                uid(),
                cid,
                g.user["id"],
                g.user["id"],
                *values(),
            )
        finally:
            g.data = original
    for kind, key in (("community", cid), ("provider", p["id"])):
        if kind in extra:
            if pub.profile(kind, key):
                abort(409)
            if kind == "provider":
                pub.manager(p, "profile")
            rec = pub.create(kind, cid, p["id"] if kind == "provider" else None)
            execute(
                f"INSERT INTO {kind}_profiles VALUES(?,?,?)",
                rec["id"],
                key,
                json.dumps(pub.content(extra[kind])),
            )
    batch = execute(
        "INSERT INTO import_batches(public_id,community_id,source,actor) VALUES(?,?,?,?)",
        uid(),
        cid,
        source,
        g.user["id"],
    ).lastrowid
    keys = {r["external_id"] for r in records}
    for name in ("schedule", "stock"):
        if (
            not isinstance(extra.get(name, {}), dict)
            or extra.get(name, {}).keys() - keys
        ):
            abort(400)
    for r in records:
        key = r["external_id"]
        offer = r["offer"]
        rec = save(p, offer, auth)
        if key in extra.get("stock", {}):
            pub.manager(p, "inventory")
            if offer["category"] != "product":
                abort(400)
            execute(
                "UPDATE inventory SET quantity=? WHERE listing_id=?",
                pub.number(extra["stock"][key], 0, 1000000),
                rec["id"],
            )
        if key in extra.get("schedule", {}):
            calendar(rec, offer, extra["schedule"][key], [], g.user["id"])
        execute(
            "INSERT INTO import_records VALUES(?,?,?,?,?,?,?)",
            batch,
            p["id"],
            source,
            key,
            rec["id"],
            r["verified_on"],
            r["consent"],
        )
    return len(records)


def prepare(key=None):
    rehearsal()
    fields("csv", "provider", "source", "origin", "extra")
    if text("origin") != "fictional":
        abort(403)
    p = lookup("providers", text("provider"))
    coordinator(p["community_id"])
    auth = pub.manager(p)
    source = text("source").casefold()
    raw = g.data.get("csv")
    extra = g.data.get("extra", {})
    records = preview(raw, p["id"], source)
    stamp = fingerprint([source, p["id"], raw, extra, auth])
    issues = []
    seen = set()
    warnings = 0
    for r in records:
        error = r.get("error")
        if not error:
            title = r["offer"]["content"]["title"].casefold().strip()
            if title in seen or one(
                "SELECT 1 FROM listings WHERE provider_id=? AND lower(json_extract(content,'$.title'))=?",
                p["id"],
                title,
            ):
                warnings += 1
            seen.add(title)
            if r["consent"] != "granted":
                error = "consent"
            elif (local_now().date() - day(r["verified_on"])).days >= 90:
                error = "stale"
            elif r["offer"]["category"] == "product" and not one(
                """SELECT 1 FROM meeting_points WHERE community_id=? AND name_en=? AND verification_status='verified' AND withdrawn_at IS NULL AND verified_at>? AND expires_at>?""",
                p["community_id"],
                r["offer"]["point"],
                now() - 90 * 86400,
                now(),
            ):
                error = "pickup"
        if error:
            issues.append(
                (
                    r["row"],
                    error
                    if error
                    in ("duplicate", "stale", "consent", "pickup", "npr", "verified_on")
                    else "fields",
                )
            )
    if re.search(r"@|(?:\d[ -]?){9,}", str(raw) + str(extra) + source):
        issues.append((0, "private"))
    if not issues and not key:
        execute("SAVEPOINT rehearsal")
        try:
            draft(p, auth, records, source, extra)
        except (HTTPException, sqlite3.IntegrityError, TypeError, ValueError):
            issues.append((0, "supplement"))
        finally:
            execute("ROLLBACK TO rehearsal")
            execute("RELEASE rehearsal")
    if key:
        row = one("SELECT * FROM pilot_import_reviews WHERE id=?", key)
        if (
            not row
            or issues
            or row["digest"] != stamp
            or row["author"] != g.user["id"]
            or row["state"] != "approved"
            or row["at"] + 900 <= now()
        ):
            abort(409)
        count = draft(p, auth, records, source, extra)
        execute("UPDATE pilot_import_reviews SET state='drafts' WHERE id=?", key)
        return {"drafts": count}
    summary = {
        "rows": len(records),
        "invalid": len(issues),
        "duplicates": sum(x[1] == "duplicate" for x in issues),
        "similar": warnings,
        "origin": "fictional",
        "publication": "disabled",
        "partner": "unverified",
    }
    key = uid()
    execute(
        "INSERT INTO pilot_import_reviews VALUES(?,?,?,?,?,?,?,?,?,?)",
        key,
        p["community_id"],
        p["id"],
        g.user["id"],
        "fictional",
        source,
        stamp,
        "invalid" if issues else "preview",
        json.dumps(summary),
        now(),
    )
    for line, issue in issues:
        execute("INSERT INTO pilot_import_issues VALUES(?,?,?)", key, line, issue)
    return {"id": key, **summary, "issues": issues}
