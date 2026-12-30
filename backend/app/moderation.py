from flask import abort, g

from .audit import audit
from .db import execute, one, rows
from .security import now
from .validation import choice, fields, text
from .workflow_history import event
from .workflow_validation import assignment, receipt, version


def queue():
    return rows(
        """SELECT id,score,comment,tags,state,version,created FROM visitor_feedback f WHERE state IN ('pending','approved','hidden')
        AND author<>? AND NOT EXISTS(SELECT 1 FROM workflow_items i JOIN providers p ON i.provider_id=p.id
        WHERE i.part_id=f.part_id AND p.owner_user_id=?) ORDER BY created""",
        g.user["id"],
        g.user["id"],
    )


def review(key):
    fields("version", "decision", "reason")
    row = next((r for r in queue() if r["id"] == key), None)
    if not row:
        abort(403)
    decision = choice("decision", ("approved", "hidden", "rejected"))
    if (
        row["version"] != g.data.get("version")
        or decision
        not in {
            "pending": ("approved", "rejected"),
            "approved": ("hidden",),
            "hidden": ("approved", "rejected"),
        }[row["state"]]
    ):
        abort(409)
    execute(
        "UPDATE visitor_feedback SET state=?,version=version+1 WHERE id=?",
        decision,
        key,
    )
    execute(
        "INSERT INTO feedback_moderation(feedback,reviewer,decision,reason,at) VALUES(?,?,?,?,?)",
        key,
        g.user["id"],
        decision,
        text("reason", 200),
        now(),
    )
    audit("feedback." + decision, key)
    return {"ok": True}


def turn(i):
    return one(
        """SELECT t.id,t.entry_id,e.last_turn FROM rotation_events t
          JOIN rotation_entries e ON e.id=t.entry_id WHERE t.assignment_id=?""",
        i["assignment_id"],
    )


def request_turn(i, w):
    version(w, "reason")
    if w["state"] not in ("cancelled", "no_show") or i["owner_user_id"] == g.user["id"]:
        abort(409)
    if not turn(i) or one(
        "SELECT 1 FROM workflow_events WHERE item_id=? AND event='turn_requested'",
        i["id"],
    ):
        abort(409)
    event(w, "turn_requested", item=i["id"], note=text("reason", 160))
    return receipt(w)


def turns():
    return rows(
        """SELECT e.id,e.note reason,i.title,p.display_name provider FROM workflow_events e
        JOIN workflow_items i ON i.id=e.item_id JOIN providers p ON p.id=i.provider_id
        JOIN request_parts b ON b.id=e.part_id JOIN booking_requests r ON r.id=b.request_id
        JOIN booking_workflows w ON w.part_id=e.part_id
        WHERE e.event='turn_requested' AND w.state IN ('cancelled','no_show')
        AND ? NOT IN (e.actor,r.owner_id,coalesce(p.owner_user_id,-1))
        AND NOT EXISTS(SELECT 1 FROM workflow_events x WHERE x.item_id=i.id AND x.event IN ('turn_corrected','turn_rejected'))
        AND NOT EXISTS(SELECT 1 FROM provider_responses x WHERE x.item_id=i.id AND x.actor=?)
        ORDER BY e.id""",
        g.user["id"],
        g.user["id"],
    )


def review_turn(key):
    fields("decision", "reason")
    if not any(row["id"] == key for row in turns()):
        abort(403)
    i, w = assignment(
        one("SELECT item_id FROM workflow_events WHERE id=?", key)["item_id"]
    )
    reason = text("reason", 160)
    action = "turn_rejected"
    if choice("decision", ("approved", "rejected")) == "approved":
        action = "turn_corrected"
        t = turn(i)
        # Keep the historical turn. Never roll back a more recent acceptance.
        if t["last_turn"] == t["id"]:
            execute(
                """UPDATE rotation_entries SET last_turn=(
                SELECT max(t.id) FROM rotation_events t WHERE t.entry_id=? AND t.id<?
                AND NOT EXISTS(SELECT 1 FROM reservations r JOIN workflow_events e ON e.item_id=r.id
                   WHERE r.assignment_id=t.assignment_id AND e.event='turn_corrected')
                ) WHERE id=? AND last_turn=?""",
                t["entry_id"],
                t["id"],
                t["entry_id"],
                t["id"],
            )
    event(w, action, item=i["id"], note=reason)
    audit(action, i["id"])
    return receipt(w)
