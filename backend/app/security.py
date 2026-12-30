import hashlib
import secrets
import sqlite3
import time
from functools import wraps

from flask import abort, current_app, g, jsonify, request
from itsdangerous import BadData, URLSafeTimedSerializer
from werkzeug.exceptions import HTTPException

from .audit import audit
from .db import execute, get_db, one, uid

COOKIE = "sy_session"
MAX_AGE = 43200


def now():
    return int(time.time())


def token():
    return secrets.token_urlsafe(32)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def private(view):
    @wraps(view)
    def protected(*args, **kwargs):
        if not g.user:
            abort(401)
        return view(*args, **kwargs)

    return protected


def admin():
    if not g.user["is_admin"]:
        abort(403)


def begin_write():
    for attempt in range(3):
        try:
            execute("BEGIN IMMEDIATE")
            return
        except sqlite3.OperationalError as error:
            if getattr(error,"sqlite_errorcode",None) not in (sqlite3.SQLITE_BUSY,sqlite3.SQLITE_LOCKED) or attempt==2:
                raise
            g.busy_retries=g.get("busy_retries",0)+1
            time.sleep(0.025*(attempt+1))


def rate_limit(operation, identifier=""):
    # Commit attempts separately so a denied request still consumes its allowance.
    with get_db():
        begin_write()
        for scope, limit in [(request.remote_addr or "local", 60), (identifier, 8)]:
            if not scope:
                continue
            key = digest(operation + "|" + scope)
            count = one(
                "SELECT COUNT(*) n FROM auth_attempts WHERE bucket=? AND created_at>?",
                key,
                now() - 600,
            )
            if count["n"] >= limit:
                abort(429)
            execute("INSERT INTO auth_attempts(bucket) VALUES(?)", key)


def idle_time(user):
    if user["is_admin"]:
        return 900
    member = one(
        "SELECT 1 FROM memberships WHERE user_id=? AND status='active' LIMIT 1",
        user["id"],
    )
    return 1800 if member else 3600


def load_user():
    g.user = None
    g.login = None
    sid = request.cookies.get(COOKIE)
    if not sid:
        return
    session = one(
        "SELECT * FROM sessions WHERE token_hash=? AND revoked_at IS NULL", digest(sid)
    )
    if not session:
        return
    user = one(
        "SELECT * FROM users WHERE id=? AND account_status='active'", session["user_id"]
    )
    if (
        not user
        or session["expires_at"] <= now()
        or session["last_seen"] + idle_time(user) <= now()
    ):
        execute("UPDATE sessions SET revoked_at=? WHERE id=?", now(), session["id"])
        g.expired = session["id"]
        return
    g.user = user
    g.login = session
    if request.path != "/api/auth/me" and request.args.get("poll")!="1":
        session["last_seen"] = now()
        execute(
            "UPDATE sessions SET last_seen=? WHERE id=?",
            session["last_seen"],
            session["id"],
        )


def create_session(user):
    if g.login:
        execute("UPDATE sessions SET revoked_at=? WHERE id=?", now(), g.login["id"])
    raw = token()
    execute(
        """INSERT INTO sessions(public_id,user_id,token_hash,created_at,last_seen,expires_at)
        VALUES(?,?,?,?,?,?)""",
        uid(),
        user["id"],
        digest(raw),
        now(),
        now(),
        now() + MAX_AGE,
    )
    g.new_cookie = raw
    g.user = user


def revoke_all(user_id):
    execute(
        "UPDATE sessions SET revoked_at=? WHERE user_id=? AND revoked_at IS NULL",
        now(),
        user_id,
    )
    execute("DELETE FROM recovery_requests WHERE user_id=?", user_id)


def cookie(response, name, value, max_age):
    response.set_cookie(
        name,
        value,
        max_age=max_age,
        httponly=True,
        samesite="Lax",
        secure=current_app.config["APP_ENV"] in ("production", "staging"),
        path="/",
    )


def csrf_token():
    nonce = request.cookies.get("sy_nonce") or token()
    signature = current_app.extensions["csrf"].dumps(
        [digest(nonce), digest(request.cookies.get(COOKIE, ""))]
    )
    response = jsonify(csrf=signature)
    cookie(response, "sy_nonce", nonce, MAX_AGE)
    return response


def verify_csrf():
    origin = request.headers.get("Origin")
    if origin and origin != request.host_url.rstrip("/"):
        abort(403)
    if request.headers.get("Sec-Fetch-Site") == "cross-site":
        abort(403)
    try:
        pair = current_app.extensions["csrf"].loads(
            request.headers.get("X-CSRF-Token", ""), max_age=1800
        )
    except BadData:
        abort(403)
    if not pair[0] or pair != [
        digest(request.cookies.get("sy_nonce", "")),
        digest(request.cookies.get(COOKIE, "")),
    ]:
        abort(403)


def install_security(app):
    app.extensions["pickup_secret"]=(app.secret_key or token()).encode()
    app.config["MAX_CONTENT_LENGTH"] = 16384
    app.extensions["csrf"] = URLSafeTimedSerializer(
        app.secret_key or token(), salt="sy-csrf"
    )
    app.add_url_rule("/api/auth/csrf", "csrf", csrf_token)

    @app.before_request
    def prepare():
        if request.blueprint != "api":
            return
        for key in ("new_cookie", "clear_cookie", "expired", "login", "user"):
            g.pop(key, None)
        g.data = {}
        # Catalogue reads share a consistent snapshot and never renew a login.
        if request.method in ("GET", "HEAD") and request.path.startswith(
            "/api/public/"
        ):
            execute("BEGIN")
            return
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            verify_csrf()
            if request.path.startswith(
                (
                    "/api/planner/",
                    "/api/itineraries",
                    "/api/requests",
                    "/api/coordinator/",
                )
            ):
                request.max_content_length = 65536
            if request.endpoint == "api.csv_import" or request.path.startswith("/api/pilot-imports"):
                request.max_content_length = 160000
            if not request.is_json:
                abort(415)
            g.data = request.get_json()
            if not isinstance(g.data, dict):
                abort(400)
            rate_limit(
                request.endpoint, str(g.data.get("identifier", "")).strip().casefold()
            )
        if request.path.startswith(("/api/discovery/", "/api/planner/")):
            execute("BEGIN")
            return
        begin_write()
        load_user()
        if g.user and request.path.startswith(("/api/coordinator/","/api/allocations/","/api/reservations/","/api/allocation-overrides/","/api/trips","/api/workflows/","/api/provider/tasks","/api/fulfilment/","/api/pickup/","/api/disputes","/api/requests","/api/request-parts/","/api/feedback","/api/notifications")):
            from .workflow_deadlines import process
            process()

    @app.errorhandler(HTTPException)
    def rejected(error):
        return jsonify(error=error.name), error.code

    @app.errorhandler(sqlite3.IntegrityError)
    def conflict(_error):
        return jsonify(error="Conflict"), 409

    @app.errorhandler(sqlite3.Error)
    def database_error(_error):
        return jsonify(error="Database unavailable"), 503

    @app.after_request
    def finish(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        if request.blueprint != "api":
            return response
        db = g.get("db")
        if not db:
            return response
        if response.status_code >= 400:
            db.rollback()
            if g.get("expired"):
                execute("UPDATE sessions SET revoked_at=? WHERE id=?", now(), g.expired)
            if (
                response.status_code in (401, 403)
                and request.endpoint
                and request.path != "/api/auth/me"
            ):
                audit(
                    request.endpoint, outcome="denied", reason=str(response.status_code)
                )
        elif g.get("new_cookie"):
            cookie(response, COOKIE, g.new_cookie, MAX_AGE)
        elif g.get("login"):
            deadline = min(
                g.login["last_seen"] + idle_time(g.user), g.login["expires_at"]
            )
            response.headers["X-Session-Seconds"] = str(max(0, deadline - now()))
        if g.get("clear_cookie") or (g.get("expired") and not g.get("new_cookie")):
            response.delete_cookie(COOKIE)
        if response.status_code<400 and request.method in ("POST","PUT","PATCH","DELETE") and g.get("user"):
            from .reservations import sweep
            from .workflow_deadlines import synchronize
            sweep()
            synchronize()
        db.commit()
        return response
