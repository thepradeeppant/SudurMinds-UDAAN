from flask import abort, g

from .db import execute, one
from .financial_history import record
from .financial_permissions import financial_access, independent, local
from .refunds import remaining
from .security import now
from .validation import fields, text


def allowed(e, shares):
    x = shares[0]
    u = g.user["id"]
    if e["actor"] == u:
        return False
    if e["kind"] == "payment" and x["kind"] != "group":
        return u == x["organizer"] or independent(shares, e["actor"])
    if e["kind"] == "settlement" and x["owner_user_id"]:
        return financial_access(x) == "owner"
    return independent(shares, e["actor"])


def verify(e, shares):
    fields("approve", "evidence")
    approved = g.data.get("approve")
    if type(approved) != bool:
        abort(400)
    if approved:
        for x in shares:
            if x["blocked"]:
                abort(409)
            if e["authority"] == "coordinator" or e["parent"]:
                if not local(x, e["actor"]):
                    abort(409)
            elif financial_access(x, e["actor"]) != e["authority"]:
                abort(409)
            amount = next(r["share"] for r in x["events"] if r["id"] == e["id"])
            if e["kind"] == "payment" and x["outstanding"] < amount:
                abort(409)
            if e["kind"] == "settlement":
                if x["unsettled"] < amount:
                    abort(409)
                if not x["owner_user_id"] and not financial_access(x, e["actor"]):
                    abort(409)
            if e["parent"]:
                parent = one("SELECT * FROM financial_entries WHERE id=?", e["parent"])
                if remaining(parent, x, e["id"]) < amount:
                    abort(409)
    execute(
        "INSERT INTO financial_verifications VALUES(?,?,?,?,?)",
        e["id"],
        g.user["id"],
        approved,
        text("evidence"),
        now(),
    )
    record(shares, "verified" if approved else "rejected", e["id"])
    return {"verified": approved}
