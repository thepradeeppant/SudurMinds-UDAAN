"""Local activity only. A past notification never grants access to a part."""

from flask import abort, g, has_request_context, request

from .audit import audit
from .db import execute, rows, uid
from .security import now


def recipients(cid):
    return [
        m["user_id"]
        for m in rows(
            """SELECT DISTINCT user_id FROM memberships m
        JOIN users u ON u.id=m.user_id JOIN communities c ON c.id=m.community_id
        WHERE m.community_id=? AND m.role='coordinator' AND m.status='active'
        AND u.account_status='active' AND c.status='active'""",
            cid,
        )
    ]


def record(part, event, role, note=""):
    actor = None if role == "system" else g.user["id"]
    eid = execute(
        """INSERT INTO request_events(part_id,actor_id,role,revision,event,note,created_at)
        VALUES(?,?,?,?,?,?,?)""",
        part["id"],
        actor,
        role,
        part["revision"],
        event,
        note,
        now(),
    ).lastrowid
    if role == "coordinator":
        audit("request." + event, part["id"], part["community_id"])
    # Keep both histories, but notify through the more specific workflow once.
    if has_request_context() and request.environ.pop("sajha.workflow_notice", None) == (
        part["id"],
        event,
    ):
        return
    targets = [(part["owner_id"], "traveller")]
    targets.extend(
        (user, "coordinator")
        for user in recipients(part["community_id"])
        if user != part["owner_id"]
    )
    for user, scope in targets:
        if user != actor or event == "submitted":
            execute(
                "INSERT INTO notifications VALUES(?,?,?,?,NULL)",
                uid(),
                user,
                eid,
                scope,
            )


def expire():
    for p in rows(
        """SELECT p.*,r.owner_id,q.id quote FROM request_parts p
         JOIN booking_requests r ON p.request_id=r.id JOIN request_quotes q ON q.part_id=p.id
         WHERE q.result='open' AND q.expires_at<=?""",
        now(),
    ):
        execute(
            "UPDATE request_quotes SET result='expired',decided_at=? WHERE id=?",
            now(),
            p["quote"],
        )
        execute(
            "UPDATE request_parts SET status='expired',version=version+1 WHERE id=?",
            p["id"],
        )
        execute(
            "UPDATE booking_requests SET updated_at=?,version=version+1 WHERE id=?",
            now(),
            p["request_id"],
        )
        record(p, "expired", "system")


def inbox():
    expire()
    from .financial_history import notices as financial_notices
    from .notification_queue import inbox as workflow_inbox

    notices = rows(
        """SELECT n.id,n.read_at,n.audience,e.event,e.created_at,r.reference,p.community,
          CASE n.audience WHEN 'traveller' THEN r.id ELSE p.id END target
          FROM notifications n JOIN request_events e ON e.id=n.event_id
          JOIN request_parts p ON p.id=e.part_id JOIN booking_requests r ON r.id=p.request_id
          WHERE n.recipient=? AND ((n.audience='traveller' AND r.owner_id=n.recipient)
          OR (n.audience='coordinator' AND EXISTS(SELECT 1 FROM memberships m
          JOIN communities c ON c.id=m.community_id WHERE m.community_id=p.community_id
          AND m.user_id=n.recipient AND m.status='active' AND m.role='coordinator' AND c.status='active')))
          ORDER BY e.id DESC""",
        g.user["id"],
    )
    return sorted(
        notices + workflow_inbox()+financial_notices(), key=lambda n: n["created_at"], reverse=True
    )


def mark(key=None):
    notices = inbox()
    if key and not any(n["id"] == key for n in notices):
        abort(404)
    for n in notices:
        if not n["read_at"] and (not key or n["id"] == key):
            table = "workflow_notifications" if n.get("workflow") else "notifications"
            if n["event"]=="finance": table="financial_events"
            execute(f"UPDATE {table} SET read_at=? WHERE id=?", now(), n["id"])
    return {"read": True}
