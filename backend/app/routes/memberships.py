from flask import abort, g, request

from ..audit import audit
from ..db import execute, one, rows, uid
from ..permissions import community, coordinator, lookup, membership
from ..security import admin, digest, now, private, token
from ..validation import choice, contact, fields, text
from . import api
from .auth import confirm_password


@api.get("/communities")
@private
def communities():
    return {
        "communities": rows(
            "SELECT public_id,name_en,name_ne FROM communities WHERE status='active' ORDER BY name_en"
        )
    }


@api.get("/memberships")
@private
def roster():
    cid = community(request.args.get("community", ""))
    if not g.user["is_admin"]:
        coordinator(cid)
    return {
        "memberships": rows(
            """SELECT m.public_id,m.role,m.status,u.display_name,u.public_id AS account
        FROM memberships m JOIN users u ON u.id=m.user_id
        WHERE m.community_id=? AND m.status!='revoked' AND u.account_status='active'""",
            cid,
        )
    }


def revoke(member):
    execute(
        "UPDATE memberships SET status='revoked',revoked_at=? WHERE id=?",
        now(),
        member["id"],
    )
    execute(
        "UPDATE delegations SET revoked_at=? WHERE membership_id=? AND revoked_at IS NULL",
        now(),
        member["id"],
    )
    if member["role"] == "provider":
        execute(
            "UPDATE providers SET verification_status='suspended' WHERE owner_user_id=? AND community_id=?",
            member["user_id"],
            member["community_id"],
        )
        execute(
            """UPDATE delegations SET revoked_at=? WHERE provider_id IN
           (SELECT id FROM providers WHERE owner_user_id=? AND community_id=?) AND revoked_at IS NULL""",
            now(),
            member["user_id"],
            member["community_id"],
        )
    else:
        execute(
            "DELETE FROM invitations WHERE issued_by=? AND community_id=? AND used_at IS NULL",
            member["user_id"],
            member["community_id"],
        )
    audit("membership.revoke", member["public_id"], member["community_id"])


def revoke_roles(user_id):
    for member in rows(
        "SELECT * FROM memberships WHERE user_id=? AND status!='revoked'", user_id
    ):
        revoke(member)


@api.post("/memberships/<public>/revoke")
@private
def revoke_membership(public):
    fields("current_password")
    confirm_password()
    member = lookup("memberships", public)
    if not g.user["is_admin"]:
        if member["role"] != "provider" or member["user_id"] == g.user["id"]:
            abort(403)
        coordinator(member["community_id"])
    revoke(member)
    return {"ok": True}


@api.post("/invitations")
@api.post("/admin/coordinators")
@private
def invite():
    fields(
        "identifier", "community", "role", "nomination_reference", "current_password"
    )
    cid = community(text("community"))
    role = choice("role", ("coordinator", "provider"))
    if request.path.endswith("/coordinators") and role != "coordinator":
        abort(400)
    nomination = None
    if role == "coordinator":
        admin()
        nomination = text("nomination_reference")
    elif not g.user["is_admin"]:
        coordinator(cid)
    confirm_password()
    col, recipient = contact()
    if g.user[col] == recipient:
        abort(403)
    raw = token()
    public = uid()
    execute(
        """INSERT INTO invitations(public_id,community_id,role,recipient,issued_by,token_hash,expires_at,nomination_reference)
       VALUES(?,?,?,?,?,?,?,?)""",
        public,
        cid,
        role,
        recipient,
        g.user["id"],
        digest(raw),
        now() + 604800,
        nomination,
    )
    audit("invitation.issue", public, cid)
    return {"code": raw}, 201


@api.post("/invitations/accept")
@private
def accept():
    fields("code")
    inv = one(
        """SELECT i.*,u.is_admin FROM invitations i JOIN users u ON i.issued_by=u.id
       JOIN communities c ON c.id=i.community_id
       WHERE i.token_hash=? AND i.used_at IS NULL AND i.expires_at>? AND c.status='active'
       AND u.account_status='active'""",
        digest(text("code", 128)),
        now(),
    )
    if not inv or inv["recipient"] not in (g.user["email"], g.user["phone"]):
        abort(403)
    cid = inv["community_id"]
    if not inv["is_admin"] and not membership(cid, "coordinator", inv["issued_by"]):
        abort(403)
    role = inv["role"]
    if role == "provider":
        from .providers import enroll

        enroll(cid, g.user["display_name"], inv["public_id"])
    else:
        if not inv["is_admin"]:
            abort(403)
        execute(
            """INSERT INTO memberships(public_id,user_id,community_id,role,status,approved_by,approved_at,nomination_reference)
           VALUES(?,?,?,'coordinator','active',?,?,?)""",
            uid(),
            g.user["id"],
            cid,
            inv["issued_by"],
            now(),
            inv["nomination_reference"],
        )
    execute("UPDATE invitations SET used_at=? WHERE id=?", now(), inv["id"])
    audit("invitation.accept", inv["public_id"], cid)
    return {"ok": True}
