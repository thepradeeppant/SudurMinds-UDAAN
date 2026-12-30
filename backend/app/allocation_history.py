from flask import g

from .audit import audit
from .db import execute, one, rows
from .security import now


def event(allocation, action, note="", authority=None, system=False):
    a = one(
        """SELECT a.version,p.community_id FROM allocations a JOIN request_parts p ON a.part_id=p.id WHERE a.id=?""",
        allocation,
    )
    actor = None if system else g.user["id"]
    execute(
        """INSERT INTO allocation_events(allocation_id,version,event,actor,authority,note)
        VALUES(?,?,?,?,?,?)""",
        allocation,
        a["version"],
        action,
        actor,
        authority,
        note,
    )
    if not system:
        audit(
            "allocation." + action, allocation, a["community_id"], authority=authority
        )


def change(allocation, state, action, note="", authority=None, system=False):
    execute(
        "UPDATE allocations SET state=?,version=version+1,updated_at=? WHERE id=?",
        state,
        now(),
        allocation,
    )
    event(allocation, action, note, authority, system)


def timeline(key):
    return rows(
        """SELECT e.version,e.event,e.created_at,e.note,u.display_name actor,e.authority
        FROM allocation_events e LEFT JOIN users u ON e.actor=u.id WHERE allocation_id=? ORDER BY e.id DESC""",
        key,
    )
