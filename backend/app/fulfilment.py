from flask import abort, g

from . import reservations
from .db import execute
from .publication import number
from .security import now
from .validation import text
from .workflow_history import event
from .workflow_validation import LIVE, WAIT, current, receipt, version


def record(i, action, amount, evidence=""):
    execute(
        "INSERT INTO fulfilment_events(item_id,actor,event,quantity,evidence,at) VALUES(?,?,?,?,?,?)",
        i["id"],
        g.user["id"],
        action,
        amount,
        evidence,
        now(),
    )


def outcome(w):
    active = current(w)
    if active and all(
        i["state"] == "completed" and i["quantity"] == i["actual"] for i in active
    ):
        return "completed"
    if any(
        i["state"] == "completed"
        or i["actual"] is not None
        and i["actual"] != i["quantity"]
        for i in active
    ):
        return "partial"
    return "progress"


def finish(i, amount, evidence=""):
    if i["state"] not in ("delivered", "ready") or i["reservation"] != "committed":
        abort(409)
    if not execute(
        "UPDATE reservations SET state='released' WHERE id=? AND state='committed'",
        i["id"],
    ).rowcount:
        abort(409)
    execute(
        "UPDATE workflow_items SET state='completed',actual=?,completed_at=? WHERE id=?",
        amount,
        now(),
        i["id"],
    )
    record(i, "received", amount, evidence)
    from .earning_items import snapshot
    snapshot(i,amount)


def act(i, w, op, auth):
    key = i["id"]
    if op == "withdraw":
        version(w, "reason")
        if (
            w["state"] not in WAIT + LIVE
            or i["state"] not in ("accepted", "ready")
            or now() >= w["starts"]
        ):
            abort(409)
        reason = text("reason", 200)
        reservations.release(w["allocation_id"], key, reason)
        execute("UPDATE reservations SET state='declined' WHERE id=?", key)
        execute("UPDATE workflow_items SET state='declined' WHERE id=?", key)
        execute(
            "UPDATE booking_workflows SET confirmed_at=NULL,consent_due=NULL WHERE part_id=?",
            w["part_id"],
        )
        event(w, "withdrawn", "reallocate", key, reason, auth)
        return receipt(w)
    if (
        w["state"] not in LIVE
        or not w["confirmed_at"]
        or i["reservation"] != "committed"
    ):
        abort(409)
    if op == "report-absence":
        version(w, "reason")
        if now() < i["start_at"] + 1800 or i["state"] not in ("accepted", "ready"):
            abort(409)
        event(w, "absence_reported", item=key, note=text("reason", 160), authority=auth)
        return receipt(w)
    if op == "deliver":
        version(w, "quantity", "reference")
        if i["state"] != "accepted":
            abort(409)
        product = i["category"] == "product"
        if not product and now() < i["start_at"]:
            abort(409)
        amount = number(g.data.get("quantity"), 1, i["quantity"])
        state = "ready" if product else "delivered"
        ref = text("reference") if auth != "owner" else ""
        execute(
            "UPDATE workflow_items SET state=?,actual=?,delivered_at=? WHERE id=?",
            state,
            amount,
            now(),
            key,
        )
        record(i, state, amount, ref)
        event(w, state, outcome(w) if not product else w["state"], key, authority=auth)
    elif op == "receive":
        version(w, "reference")
        if i["state"] != "delivered" or i["category"] == "product":
            abort(409)
        ref = ""
        if auth != "traveller":
            if now() < i["delivered_at"] + 172800 or i["owner_user_id"] == g.user["id"]:
                abort(409)
            ref = text("reference")
        finish(i, i["actual"], ref)
        event(w, "received", outcome(w), key, authority=auth)
    else:
        abort(404)
    return receipt(w)
