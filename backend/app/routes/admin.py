from flask import abort, g, request

from ..audit import audit
from ..db import execute, rows
from ..permissions import community, coordinator, lookup
from ..security import admin, digest, now, private, revoke_all, token
from ..validation import fields, text
from . import api
from .auth import confirm_password


@api.get("/admin/users")
@private
def users():
    admin()
    return {
        "users": rows(
            """SELECT public_id, display_name, account_status, is_admin FROM users WHERE account_status!='closed' ORDER BY display_name"""
        ),
        "requests": rows(
            """SELECT r.public_id,u.display_name,u.public_id AS account FROM recovery_requests r
        JOIN users u ON u.id=r.user_id WHERE r.expires_at>? AND r.approved_by IS NULL AND u.account_status='active'""",
            now(),
        ),
    }


@api.post("/admin/users/<public>/<action>")
@private
def account_status(public, action):
    admin()
    fields("current_password")
    confirm_password()
    target = lookup("users", public)
    if target["is_admin"] or target["id"] == g.user["id"]:
        abort(403)
    if action not in ("restore", "suspend"):
        abort(404)
    after, before = (
        ("suspended", "active") if action == "suspend" else ("active", "suspended")
    )
    if target["account_status"] != before:
        abort(409)
    execute(
        "UPDATE users SET account_status=?,updated_at=? WHERE id=?",
        after,
        now(),
        target["id"],
    )
    revoke_all(target["id"])
    if action == "suspend":
        execute(
            "DELETE FROM invitations WHERE issued_by=? AND used_at IS NULL",
            target["id"],
        )
    audit("account." + action, public)
    return {"ok": True}


@api.post("/admin/recovery/<public>/authorize")
@private
def authorize(public):
    admin()
    fields("current_password", "evidence_reference")
    confirm_password()
    r = lookup("recovery_requests", public)
    if r["approved_by"] or r["expires_at"] <= now() or r["user_id"] == g.user["id"]:
        abort(409)
    raw = token()
    execute(
        """UPDATE recovery_requests SET approved_by=?,token_hash=?,evidence_reference=?,expires_at=? WHERE id=?""",
        g.user["id"],
        digest(raw),
        text("evidence_reference"),
        now() + 900,
        r["id"],
    )
    audit("recovery.authorize", public)
    return {"code": raw}


@api.get("/audit-events")
@private
def events():
    if g.user["is_admin"] and not request.args.get("community"):
        items = rows("""SELECT e.action,e.created_at,e.target,e.outcome,e.reason,u.public_id actor,c.public_id community
            FROM audit_events e LEFT JOIN users u ON e.actor_id=u.id LEFT JOIN communities c ON c.id=e.community_id
            ORDER BY e.id DESC LIMIT 200""")
    else:
        cid = community(request.args.get("community", ""))
        coordinator(cid)
        items = rows(
            """SELECT action,created_at,outcome FROM audit_events WHERE community_id=?
             AND (action LIKE 'provider.%' OR action LIKE 'membership.%' OR action LIKE 'delegation.%')
             ORDER BY id DESC LIMIT 100""",
            cid,
        )
    return {"events": items}
