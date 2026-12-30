import json

from flask import abort, current_app, g

from .availability import day
from .db import execute, one, uid
from .impact_reporting import summary
from .permissions import coordinator
from .provenance import origin
from .reconciliation import items
from .security import now
from .validation import choice, text


def redacted(r):
    threshold = current_app.config["REPORT_PRIVACY_THRESHOLD"]
    if sum(p["net"] > 0 for p in r["providers"]) < threshold:
        return {"suppressed": True}
    return {k: r[k] for k in ("from", "to", "origin")} | {
        "revenue": r["metrics"].get("net", 0),
        "contributors": sum(p["net"] > 0 for p in r["providers"]),
    }


def publish(cid):
    if not current_app.config["IMPACT_PUBLICATION_ENABLED"] or origin() != "fictional":
        abort(403)
    coordinator(cid)
    op = choice("action", ("propose", "approve", "withdraw"))
    if op == "propose":
        a, b = day(text("from")), day(text("to"))
        from .availability import DAY

        if a.day != 1 or (b + DAY).day != 1 or a.month != b.month or a.year != b.year:
            abort(400)
        content = redacted(summary(items("i.community=?", cid), a, b))
        if content.get("suppressed"):
            abort(409)
        key = uid()
        execute(
            "INSERT INTO impact_publications VALUES(?,?,?,NULL,'pending',?,?,?)",
            key,
            cid,
            g.user["id"],
            str(a),
            json.dumps(content),
            now(),
        )
    else:
        key = text("id")
        row = one(
            "SELECT * FROM impact_publications WHERE id=? AND community=?", key, cid
        )
        if not row:
            abort(404)
        if op == "approve" and (
            row["state"] != "pending" or row["author"] == g.user["id"]
        ):
            abort(403)
        execute(
            "UPDATE impact_publications SET state=?,reviewer=? WHERE id=?",
            "approved" if op == "approve" else "withdrawn",
            g.user["id"],
            key,
        )
    return {"id": key}


def public(cid):
    if not current_app.config["IMPACT_PUBLICATION_ENABLED"] or origin() != "fictional":
        return {}
    row = one(
        "SELECT * FROM impact_publications WHERE community=? AND state='approved' ORDER BY rowid DESC LIMIT 1",
        cid,
    )
    if not row:
        return {}
    d = json.loads(row["content"])
    current = redacted(
        summary(items("i.community=?", cid), day(d["from"]), day(d["to"]))
    )
    return d if current == d else {}
