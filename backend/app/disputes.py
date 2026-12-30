from flask import abort, g

from .db import execute, one, rows, uid
from .security import now
from .validation import fields, text
from .workflow_history import event
from .workflow_validation import (
    LIVE,
    allowed_work,
    assignment,
    authorize,
    receipt,
    version,
)


def access(i, w):
    if w["owner_id"] == g.user["id"]:
        return "traveller"
    if i["owner_user_id"] == g.user["id"]:
        return authorize(i, w, "provider")
    return authorize(i, w, "coordinator")


def open_case(i, w, role):
    version(w, "reason")
    if w["state"] not in LIVE + ("completed", "no_show", "suspended") or i["state"] in (
        "released",
        "declined",
        "expired",
        "cancelled",
    ):
        abort(409)
    key = uid()
    execute(
        "INSERT INTO booking_disputes VALUES(?,?,?,?,?,?,NULL,NULL,NULL)",
        key,
        i["id"],
        g.user["id"],
        text("reason", 300),
        now(),
        int(role not in ("owner", "traveller")),
    )
    execute(
        """UPDATE booking_workflows SET prior=CASE WHEN state='suspended' THEN 'suspended/'||coalesce(prior,'reallocate')
              ELSE state END WHERE part_id=?""",
        w["part_id"],
    )
    execute("UPDATE booking_requests SET closed_at=NULL WHERE id=?", w["request_id"])
    event(w, "disputed", "disputed", i["id"])
    return receipt(w) | {"id": key}


def resolver(d, i, w):
    if g.user["id"] in (d["reporter"], w["owner_id"], i["owner_user_id"]):
        return False
    if d["escalated"]:
        return bool(g.user["is_admin"])
    return bool(allowed_work(w))


def visible():
    result = []
    for d in rows("""SELECT d.* FROM booking_disputes d JOIN workflow_items i ON d.item_id=i.id
        JOIN booking_workflows w ON w.part_id=i.part_id AND w.cycle=i.cycle ORDER BY d.opened DESC"""):
        i, w = assignment(d["item_id"])
        manager = allowed_work(w)
        participant = g.user["id"] in (w["owner_id"], i["owner_user_id"])
        if (
            not manager
            and not participant
            and not (g.user["is_admin"] and d["escalated"])
        ):
            continue
        if participant and i["owner_user_id"] == g.user["id"]:
            from .permissions import can_manage

            if not can_manage(
                one("SELECT * FROM providers WHERE id=?", i["provider_id"])
            ):
                continue
        result.append(
            {k: d[k] for k in ("id", "opened", "resolved", "escalated")}
            | {
                "title": i["title"],
                "reference": w["reference"],
                "can_resolve": resolver(d, i, w),
                "reason": d["reason"]
                if manager
                or d["reporter"] == g.user["id"]
                or (g.user["is_admin"] and d["escalated"])
                else "",
                "outcome": d["outcome"] if manager or resolver(d, i, w) else None,
                "can_escalate": bool(manager or participant),
            }
        )
    return result


def decide(d, i, w):
    fields("escalate", "reason")
    if d["resolved"] or w["state"] != "disputed":
        abort(409)
    reason = text("reason", 300)
    if g.data.get("escalate") is True:
        if d["escalated"]:
            abort(409)
        access(i, w)
        execute("UPDATE booking_disputes SET escalated=1 WHERE id=?", d["id"])
        event(w, "escalated", item=i["id"], note=reason)
    else:
        if not resolver(d, i, w):
            abort(403)
        execute(
            "UPDATE booking_disputes SET outcome=?,resolver=?,resolved=? WHERE id=?",
            reason,
            g.user["id"],
            now(),
            d["id"],
        )
        target, _, previous = w["prior"].partition("/")
        execute(
            "UPDATE booking_workflows SET prior=? WHERE part_id=?",
            previous or None,
            w["part_id"],
        )
        event(w, "resolved", target, i["id"], reason)
    return receipt(w)
