import secrets

from flask import abort, g
from werkzeug.security import check_password_hash, generate_password_hash

from ..audit import audit
from ..db import execute, one, rows, uid
from ..security import create_session, digest, now, private, revoke_all, token
from ..validation import choice, contact, fields, hash_password, password, text
from . import api

DUMMY = generate_password_hash(token(), method="scrypt:131072:8:1")


def by_contact():
    column, value = contact()
    return one(f"SELECT * FROM users WHERE {column}=?", value)


def issue_codes(user_id):
    execute("DELETE FROM recovery_codes WHERE user_id=?", user_id)
    codes = [secrets.token_hex(16) for _ in range(6)]
    for code in codes:
        execute(
            "INSERT INTO recovery_codes(user_id,code_hash) VALUES(?,?)",
            user_id,
            digest(code),
        )
    return codes


def confirm_password():
    if not check_password_hash(g.user["password_hash"], password("current_password")):
        abort(403)


@api.post("/auth/register")
def register():
    fields("identifier", "password", "display_name", "preferred_language")
    column, value = contact()
    public = uid()
    execute(
        f"""INSERT INTO users(public_id,{column},display_name,password_hash,preferred_language)
       VALUES(?,?,?,?,?)""",
        public,
        value,
        text("display_name"),
        hash_password(password()),
        choice("preferred_language", ("en", "ne")),
    )
    user = lookup_user(public)
    create_session(user)
    audit("register", public)
    return {"codes": issue_codes(user["id"])}, 201


def lookup_user(public):
    return one("SELECT * FROM users WHERE public_id=?", public)


@api.post("/auth/login")
def login():
    fields("identifier", "password")
    user = by_contact()
    valid = check_password_hash(user["password_hash"] if user else DUMMY, password())
    if not valid or not user or user["account_status"] != "active":
        abort(401)
    create_session(user)
    audit("login", user["public_id"])
    return {"ok": True}


@api.post("/auth/logout")
@private
def logout():
    fields()
    execute("UPDATE sessions SET revoked_at=? WHERE id=?", now(), g.login["id"])
    g.clear_cookie = True
    audit("logout", g.user["public_id"])
    return {"ok": True}


@api.post("/auth/password")
@private
def change_password():
    fields("current_password", "password")
    confirm_password()
    execute(
        "UPDATE users SET password_hash=?, updated_at=? WHERE id=?",
        hash_password(password()),
        now(),
        g.user["id"],
    )
    revoke_all(g.user["id"])
    create_session(g.user)
    audit("password.change", g.user["public_id"])
    return {"codes": issue_codes(g.user["id"])}


@api.post("/auth/recovery-codes")
@private
def renew_codes():
    fields("current_password")
    confirm_password()
    audit("codes.renew", g.user["public_id"])
    return {"codes": issue_codes(g.user["id"])}


@api.post("/auth/recovery/request")
def recovery_request():
    fields("identifier")
    user = by_contact()
    if (
        user
        and user["account_status"] == "active"
        and not user["is_admin"]
        and not one(
            "SELECT 1 FROM recovery_requests WHERE user_id=? AND expires_at>?",
            user["id"],
            now(),
        )
    ):
        execute(
            "INSERT INTO recovery_requests(public_id,user_id,expires_at) VALUES(?,?,?)",
            uid(),
            user["id"],
            now() + 900,
        )
        audit("recovery.request", user["public_id"])
    return {"ok": True}, 202


@api.post("/auth/recovery/confirm")
def recover():
    fields("identifier", "code", "password")
    user = by_contact()
    code = digest(text("code", 128))
    if not user or user["account_status"] != "active":
        abort(400)
    user_id = user["id"]
    valid = one(
        "SELECT id FROM recovery_codes WHERE user_id=? AND code_hash=? AND used_at IS NULL",
        user_id,
        code,
    )
    reset = one(
        """SELECT r.id FROM recovery_requests r JOIN users a ON r.approved_by=a.id
        WHERE r.user_id=? AND r.token_hash=? AND r.expires_at>? AND r.used_at IS NULL
        AND a.is_admin=1 AND a.account_status='active'""",
        user_id,
        code,
        now(),
    )
    if not (valid or reset):
        abort(400)
    execute(
        "UPDATE users SET password_hash=?,updated_at=? WHERE id=?",
        hash_password(password()),
        now(),
        user_id,
    )
    if valid:
        execute("UPDATE recovery_codes SET used_at=? WHERE id=?", now(), valid["id"])
    else:
        execute("DELETE FROM recovery_codes WHERE user_id=?", user_id)
    revoke_all(user_id)
    audit("recovery.complete", user["public_id"])
    return {"ok": True}


@api.get("/auth/sessions")
@private
def sessions():
    from ..security import idle_time

    return {
        "sessions": rows(
            """SELECT public_id,created_at,last_seen,id=? AS current FROM sessions
        WHERE user_id=? AND revoked_at IS NULL AND expires_at>? AND last_seen>?""",
            g.login["id"],
            g.user["id"],
            now(),
            now() - idle_time(g.user),
        )
    }


@api.delete("/auth/sessions/<public>")
@private
def end_session(public):
    fields()
    changed = execute(
        "UPDATE sessions SET revoked_at=? WHERE user_id=? AND public_id=? AND revoked_at IS NULL",
        now(),
        g.user["id"],
        public,
    )
    if not changed.rowcount:
        abort(404)
    if public == g.login["public_id"]:
        g.clear_cookie = True
    audit("session.revoke", public)
    return {"ok": True}
