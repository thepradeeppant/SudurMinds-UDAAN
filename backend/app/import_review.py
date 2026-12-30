import json

from flask import abort, g

from .db import execute, one, rows
from .permissions import membership
from .provenance import rehearsal
from .security import now
from .validation import choice, fields, text


def batches():
    rehearsal()
    result = []
    for b in rows("SELECT * FROM pilot_import_reviews ORDER BY rowid DESC"):
        if g.user["is_admin"] or membership(b["community"], "coordinator"):
            result.append(
                json.loads(b["summary"])
                | {
                    "id": b["id"],
                    "state": b["state"],
                    "own": b["author"] == g.user["id"],
                    "at": b["at"],
                    "issues": [
                        [r["line"], r["issue"]]
                        for r in rows(
                            "SELECT * FROM pilot_import_issues WHERE batch=?", b["id"]
                        )
                    ],
                }
            )
    return {"batches": result}


def decide(key):
    rehearsal()
    fields("decision", "evidence")
    b = one("SELECT * FROM pilot_import_reviews WHERE id=?", key)
    if not b:
        abort(404)
    u = g.user["id"]
    action = choice("decision", ("attested", "approved", "rejected"))
    local = membership(b["community"], "coordinator")
    if action == "attested":
        if not local or u != b["author"]:
            abort(403)
        if b["state"] != "preview":
            abort(409)
    else:
        if (
            not (local or g.user["is_admin"])
            or u == b["author"]
            or one(
                "SELECT 1 FROM providers WHERE id=? AND owner_user_id=?",
                b["provider"],
                u,
            )
        ):
            abort(403)
        if b["state"] != "attested":
            abort(409)
    if b["at"] + 900 <= now():
        abort(409)
    execute(
        "INSERT INTO pilot_import_approvals VALUES(?,?,?,?,?)",
        key,
        u,
        action,
        text("evidence"),
        now(),
    )
    execute("UPDATE pilot_import_reviews SET state=? WHERE id=?", action, key)
    return {"state": action}
