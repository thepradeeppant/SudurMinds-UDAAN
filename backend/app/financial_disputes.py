from flask import abort, g

from .db import execute, one, uid
from .financial_history import record
from .financial_permissions import independent, require
from .security import now
from .validation import fields, text


def dispute(x):
    fields("reason", "issue")
    if g.data.get("issue"):
        key = text("issue")
        d = one(
            "SELECT * FROM financial_disputes WHERE id=? AND earning=? AND resolved IS NULL",
            key,
            x["id"],
        )
        if not d:
            abort(409)
        require(independent([x], d["actor"]))
        execute(
            "UPDATE financial_disputes SET resolved=?,resolver=?,outcome=? WHERE id=?",
            now(),
            g.user["id"],
            text("reason", 200),
            key,
        )
    else:
        key = uid()
        execute(
            "INSERT INTO financial_disputes VALUES(?,?,?,?,?,NULL,NULL,NULL)",
            key,
            x["id"],
            g.user["id"],
            text("reason", 200),
            now(),
        )
    record([x], "review", key)
    return {"id": key}
