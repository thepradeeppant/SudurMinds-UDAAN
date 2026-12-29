from flask import g

from .db import execute


def audit(action, target=None, community=None, outcome="success", reason=None):
    actor = g.get("user")
    execute(
        """INSERT INTO audit_events(actor_id,community_id,action,target,outcome,reason)
        VALUES(?,?,?,?,?,?)""",
        actor["id"] if actor else None,
        community,
        action,
        target,
        outcome,
        reason,
    )
