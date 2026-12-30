from flask import g

from .db import execute, one, rows
from .security import now
from .workflow_validation import find


def event(w, action, state=None, item=None, note="", authority=None, system=False):
    from .notification_queue import enqueue

    pid = w["part_id"]
    stamp = now()
    actor = None if system or not g.get("user") else g.user["id"]
    execute(
        """UPDATE booking_workflows SET version=version+1,state=coalesce(?,state),updated=? WHERE part_id=?""",
        state,
        stamp,
        pid,
    )
    fresh = find(pid)
    eid = execute(
        """INSERT INTO workflow_events(part_id,version,event,actor,item_id,authority,note,at)
    VALUES(?,?,?,?,?,?,?,?)""",
        pid,
        fresh["version"],
        action,
        actor,
        item,
        authority,
        note,
        stamp,
    ).lastrowid
    enqueue(fresh, eid, action, item, actor)
    if state in ("completed", "cancelled", "no_show"):
        close_parent(w)
    return fresh


def close_parent(w):
    rid = w["request_id"]
    if not one(
        """SELECT 1 FROM request_parts p LEFT JOIN booking_workflows w ON w.part_id=p.id
        WHERE p.request_id=? AND p.status NOT IN ('declined','cancelled')
        AND coalesce(w.state,'') NOT IN ('completed','cancelled','no_show')""",
        rid,
    ):
        execute(
            "UPDATE booking_requests SET closed_at=coalesce(closed_at,?) WHERE id=?",
            now(),
            rid,
        )


def history(w, local=False, item=None):
    result = []
    for e in rows(
        """SELECT e.event,e.at,e.version,e.item_id,e.note,u.display_name actor,e.authority
    FROM workflow_events e LEFT JOIN users u ON u.id=e.actor WHERE e.part_id=? ORDER BY e.id DESC""",
        w["part_id"],
    ):
        if item and e["item_id"] not in (None, item):
            continue
        if not local and (
            e["event"].startswith("turn_") or e["event"] == "exception_reviewed"
        ):
            continue
        result.append(e if local else {k: e[k] for k in ("event", "at", "version")})
    return result
