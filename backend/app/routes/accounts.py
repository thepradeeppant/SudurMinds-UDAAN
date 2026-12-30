from flask import abort, g

from ..audit import audit
from ..db import execute, rows
from ..security import now, private, revoke_all
from ..validation import choice, fields, text
from . import api
from .auth import confirm_password


def memberships():
    return rows(
        """SELECT m.public_id,m.role,m.status,c.public_id community,c.name_en,c.name_ne
        FROM memberships m JOIN communities c ON c.id=m.community_id
        WHERE m.user_id=? AND c.status='active' AND m.status!='revoked'""",
        g.user["id"],
    )


@api.get("/auth/me")
@api.get("/account")
@private
def account():
    result = {
        key: g.user[key]
        for key in (
            "public_id",
            "display_name",
            "email",
            "phone",
            "preferred_language",
            "is_admin",
            "email_verified_at",
            "phone_verified_at",
        )
    }
    result["memberships"] = memberships()
    from flask import current_app
    result["rehearsal"]=current_app.config["APP_ENV"] in ("demo","testing")
    result["providers"] = rows(
        """SELECT p.public_id,p.display_name,p.verification_status,c.public_id community
        FROM providers p JOIN communities c ON c.id=p.community_id
        JOIN memberships m ON m.user_id=p.owner_user_id AND m.community_id=p.community_id
        WHERE p.owner_user_id=? AND m.status IN ('pending','active') AND m.role='provider' AND c.status='active'""",
        g.user["id"],
    )
    return result


@api.get("/account/memberships")
@private
def get_memberships():
    return {"memberships": memberships()}


@api.patch("/account")
@private
def update_profile():
    fields("display_name", "preferred_language")
    execute(
        "UPDATE users SET display_name=?,preferred_language=?,updated_at=? WHERE id=?",
        text("display_name"),
        choice("preferred_language", ("en", "ne")),
        now(),
        g.user["id"],
    )
    audit("profile.update", g.user["public_id"])
    return {"ok": True}


@api.post("/account/closure")
@private
def close():
    fields("current_password")
    confirm_password()
    if g.user["is_admin"]:
        abort(403)
    from .memberships import revoke_roles

    revoke_roles(g.user["id"])
    execute(
        "UPDATE users SET account_status='closed',closed_at=?,password_hash='' WHERE id=?",
        now(),
        g.user["id"],
    )
    revoke_all(g.user["id"])
    execute("DELETE FROM recovery_codes WHERE user_id=?", g.user["id"])
    g.clear_cookie = True
    audit("account.close", g.user["public_id"])
    return {"ok": True}
