from flask import abort, g, request

from ..audit import audit
from ..db import execute, one, rows, uid
from ..permissions import coordinator, lookup, membership, owner
from ..security import now, private
from ..validation import choice, fields, text
from . import api
from .auth import confirm_password


def check_access(p):
    if not g.user["is_admin"] and not owner(p):
        coordinator(p["community_id"])


@api.route("/providers/<public>/delegations", methods=["GET", "POST"])
@private
def permissions(public):
    p = lookup("providers", public)
    check_access(p)
    cid = p["community_id"]
    if request.method == "GET":
        return {
            "delegations": rows(
                """SELECT d.public_id,d.permission,d.expires_at,u.display_name
            FROM (SELECT * FROM delegations UNION ALL SELECT * FROM marketplace_delegations UNION ALL SELECT * FROM allocation_delegations) d
            JOIN memberships m ON m.id=d.membership_id JOIN users u ON u.id=m.user_id
            WHERE d.provider_id=? AND d.revoked_at IS NULL AND d.expires_at>? AND m.status='active'""",
                p["id"],
                now(),
            ),
            "coordinators": rows(
                """SELECT m.public_id,u.display_name FROM memberships m JOIN users u ON u.id=m.user_id
            WHERE m.community_id=? AND m.role='coordinator' AND m.status='active' AND u.account_status='active'""",
                cid,
            ),
        }
    fields("membership", "days", "permission", "consent_reference", "current_password")
    if not owner(p) and not (
        g.user["is_admin"] and p["participation_mode"] == "assisted"
    ):
        abort(403)
    if p["verification_status"] != "verified" or p["consent_status"] != "granted":
        abort(409)
    confirm_password()
    m = lookup("memberships", text("membership"))
    if (
        m["community_id"] != cid
        or m["status"] != "active"
        or m["role"] != "coordinator"
        or not membership(cid, "coordinator", m["user_id"])
    ):
        abort(403)
    days = g.data.get("days", 90)
    if type(days) is not int or not 1 <= days <= 365:
        abort(400)
    permission = choice("permission", ("profile", "household", "listing", "inventory","allocation"))
    if m["user_id"] == g.user["id"]:
        abort(403)
    table = (
        "allocation_delegations" if permission=="allocation" else
        "marketplace_delegations"
        if permission in ("listing", "inventory")
        else "delegations"
    )
    public_id = uid()
    execute(
        f"""UPDATE {table} SET revoked_at=? WHERE provider_id=? AND membership_id=? AND permission=? AND revoked_at IS NULL""",
        now(),
        p["id"],
        m["id"],
        permission,
    )
    start = now()
    execute(
        f"""INSERT INTO {table}(public_id,community_id,provider_id,membership_id,permission,consent_reference,granted_at,expires_at,recorded_by)
        VALUES(?,?,?,?,?,?,?,?,?)""",
        public_id,
        cid,
        p["id"],
        m["id"],
        permission,
        text("consent_reference"),
        start,
        start + days * 86400,
        g.user["id"],
    )
    audit(
        "delegation.grant",
        public_id,
        cid,
        provider=p["id"],
        authority="owner" if owner(p) else "administrator",
    )
    return {"public_id": public_id}, 201


@api.delete("/delegations/<public>")
@private
def withdraw(public):
    fields()
    table = (
        "allocation_delegations" if one("SELECT id FROM allocation_delegations WHERE public_id=?",public) else
        "marketplace_delegations"
        if one("SELECT id FROM marketplace_delegations WHERE public_id=?", public)
        else "delegations"
    )
    d = lookup(table, public)
    p_id = d["provider_id"]

    p = one("SELECT * FROM providers WHERE id=?", p_id)
    check_access(p)
    execute(
        f"UPDATE {table} SET revoked_at=? WHERE id=? AND revoked_at IS NULL",
        now(),
        d["id"],
    )
    audit(
        "delegation.revoke",
        public,
        d["community_id"],
        provider=p["id"],
        authority="owner"
        if owner(p)
        else "administrator"
        if g.user["is_admin"]
        else "coordinator",
    )
    return {"ok": True}
