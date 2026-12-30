from flask import abort, g, request

from ..audit import audit
from ..db import execute, one, rows, uid
from ..permissions import lookup
from ..publication import active, number
from ..security import admin, now, private
from ..validation import fields, text
from . import api


@api.route("/financial-delegations", methods=["GET", "POST"])
@private
def finance_grant():
    admin()
    if request.method == "GET":
        return {
            "options": rows(
                """SELECT p.display_name,m.public_id member,p.public_id provider,u.display_name coordinator,f.id grant_id
          FROM providers p JOIN memberships m ON m.community_id=p.community_id JOIN users u ON u.id=m.user_id
          LEFT JOIN financial_delegations f ON f.member=m.id AND f.provider=p.id AND f.revoked IS NULL AND f.expires>?
          WHERE m.status='active' AND m.role='coordinator' AND p.owner_user_id IS NULL AND p.verification_status='verified' AND p.consent_status='granted'""",
                now(),
            )
        }
    fields("provider", "member", "days", "reference", "revoke")
    p = lookup("providers", text("provider"))
    m = lookup("memberships", text("member"))
    if (
        m["community_id"] != p["community_id"]
        or m["user_id"] == g.user["id"]
        or m["role"] != "coordinator"
        or p["owner_user_id"]
    ):
        abort(403)
    if g.data.get("revoke"):
        key = text("revoke")
        if not execute(
            "UPDATE financial_delegations SET revoked=? WHERE id=? AND member=? AND provider=? AND revoked IS NULL",
            now(),
            key,
            m["id"],
            p["id"],
        ).rowcount:
            abort(409)
        audit("finance.revoke", key, p["community_id"])
    else:
        if (
            m["status"] != "active"
            or not active(p)
            or one(
                "SELECT 1 FROM financial_delegations WHERE member=? AND provider=? AND revoked IS NULL AND expires>?",
                m["id"],
                p["id"],
                now(),
            )
        ):
            abort(409)
        key = uid()
        execute(
            "INSERT INTO financial_delegations VALUES(?,?,?,?,?,?,NULL)",
            key,
            p["id"],
            m["id"],
            g.user["id"],
            text("reference"),
            now() + 86400 * number(g.data.get("days", 90), 1, 365),
        )
        audit("finance.grant", key, p["community_id"])
    return {"id": key}
