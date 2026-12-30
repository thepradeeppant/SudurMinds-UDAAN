from flask import abort, g

from .audit import audit
from .db import execute, rows, uid
from .permissions import can_manage, coordinator, lookup
from .publication import active
from .security import now
from .validation import fields, text


def link(key):
    fields("provider", "reference")
    h = lookup("households", key)
    coordinator(h["community_id"])
    p = lookup("providers", text("provider"))
    if (
        h["status"] != "active"
        or p["community_id"] != h["community_id"]
        or not active(p)
        or not can_manage(p, "household")
        or not any(
            can_manage(y, "household")
            for y in rows("SELECT * FROM providers WHERE household_id=?", h["id"])
        )
    ):
        abort(403)
    if not execute(
        "UPDATE providers SET household_id=?,updated_at=? WHERE id=? AND household_id IS NULL",
        h["id"],
        now(),
        p["id"],
    ).rowcount:
        abort(409)
    execute(
        "INSERT INTO household_links VALUES(?,?,?,?,?,?)",
        uid(),
        p["id"],
        h["id"],
        g.user["id"],
        text("reference"),
        now(),
    )
    audit("household.link", p["public_id"], p["community_id"])
    return {"linked": True}
