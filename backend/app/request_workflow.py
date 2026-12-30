from flask import abort, g

from . import bookings as b
from .db import execute, one, rows, uid
from .notifications import record
from .publication import clean
from .request_validation import revalidate
from .security import now
from .validation import fields


def cancel(p):
    from .workflow_validation import check_edit
    check_edit(p["id"],"cancel")
    if p["status"] in b.CLOSED:
        abort(409)
    b.invalidate(p, "cancelled")
    from .reservations import release_part
    release_part(p["id"],"cancelled")
    return b.transition(p, "cancelled")


def cancel_all(r):
    fields("version")
    b.check_version(r)
    if r["closed_at"]:
        abort(409)
    for row in rows("SELECT id FROM request_parts WHERE request_id=?", r["id"]):
        p = b.part(row["id"], "traveller")
        if p["status"] not in b.CLOSED:
            cancel(p)
    return b.receipt(r)


def change(p, action):
    b.check_version(p)
    fields("version", "reason", "progress")
    status = p["status"]
    if action == "cancel":
        return cancel(p)
    if status in (*b.CLOSED, "awaiting_allocation"):
        abort(409)
    if action == "requote":
        if status != "expired":
            abort(409)
        return b.transition(p, "awaiting_quote", "requote")
    if action in ("decline", "clarify"):
        reason = clean(g.data.get("reason"), 400, True)
        b.invalidate(p, "superseded")
        return b.transition(
            p,
            "declined" if action == "decline" else "revision_requested",
            action,
            reason,
        )
    if status == "quoted":
        abort(409)
    if status in ("submitted", "revision_requested"):
        return b.transition(p, "under_review")
    if status != "under_review":
        abort(409)
    if g.data.get("progress") == "allocation":
        if p["kind"] != "saved" or one("SELECT 1 FROM request_quotes WHERE part_id=? AND revision=?",p["id"],p["revision"]):
            abort(409)
        terms,items=b.current(p)
        revalidate(p, terms, items)
        check_budget(p, b.amount(items))
        return b.transition(p, "awaiting_allocation")
    return b.transition(p, "awaiting_quote")


def check_budget(p, total):
    r = one("SELECT * FROM booking_requests WHERE id=?", p["request_id"])
    other = sum(
        x["total"] or 0
        for x in b.parent(r, False)["parts"]
        if x["id"] != p["id"] and x["status"] not in b.CLOSED
    )
    if other + total > r["budget"]:
        abort(409)


def comment(p):
    fields("body")
    if p["status"] in b.CLOSED:
        abort(409)
    execute(
        "INSERT INTO request_comments VALUES(?,?,?,?,?,?)",
        uid(),
        p["id"],
        g.user["id"],
        p["role"],
        clean(g.data.get("body"), 1000, True),
        now(),
    )
    if p["role"] == "coordinator":
        execute(
            "UPDATE request_parts SET first_response=coalesce(first_response,?) WHERE id=?",
            now(),
            p["id"],
        )
    record(p, "comment", p["role"])
    return {"_parent": p["request_id"],"part_id":p["id"]}
