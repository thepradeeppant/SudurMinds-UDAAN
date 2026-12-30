import secrets
import sqlite3

import pytest
from backend.app.db import execute, get_db, one
from backend.app.migrations import upgrade
from backend.app.security import now


class Client:
    def __init__(self, app, name):
        self.app = app
        self.c = app.test_client()
        self.name = name
        self.login = name + "@example.invalid"
        self.password = secrets.token_hex(10)

    def api(self, path, status=200, method="POST", **data):
        with self.app.app_context():
            csrf = self.c.get("/api/auth/csrf").json["csrf"]
        with self.app.app_context():
            result = self.c.open(
                "/api/" + path, method=method, json=data, headers={"X-CSRF-Token": csrf}
            )
        assert result.status_code == status, (path, result.status_code, status)
        return result.json

    def get(self, path, status=200):
        return self.api(path, status, "GET")

    def register(self):
        self.codes = self.api(
            "auth/register",
            201,
            identifier=self.login,
            display_name=self.name,
            preferred_language="en",
            password=self.password,
        )["codes"]
        self.public = self.get("account")["public_id"]
        return self

    def sign_in(self, status=200):
        self.api("auth/login", status, identifier=self.login, password=self.password)


@pytest.fixture
def db(app):
    with app.app_context():
        upgrade()
        yield get_db()


def test_registration_sessions_and_password(app, db):
    a = Client(app, "demo")
    assert a.c.post("/api/auth/login", json={}).status_code == 403
    a.get("account", 401)
    values = {
        "identifier": "9876543210",
        "preferred_language": "en",
        "display_name": "Local",
    }
    a.api("auth/register", 422, password="a1#2b3c", **values)
    a.api("auth/register", 400, password=a.password, is_admin=True, **values)
    a.password = secrets.token_hex(4)
    a.login = values["identifier"]
    a.register()
    assert a.get("auth/me")["phone"] == "+9779876543210"
    a.api("auth/register", 409, password=a.password, **values)
    a.api("auth/logout")
    a.get("account", 401)
    a.api("auth/login", 401, identifier=a.login, password="invalid")
    a.sign_in()
    new = secrets.token_hex(10)
    a.api("auth/password", current_password=a.password, password=new)
    a.sign_in(401)
    a.password = new
    a.sign_in()
    with db:
        execute("UPDATE sessions SET last_seen=?", now() - 3601)
    a.get("account", 401)
    a.sign_in()
    with db:
        execute("UPDATE sessions SET expires_at=?", now() - 1)
    a.get("account", 401)


def test_recovery_single_use_and_limits(app, db):
    a = Client(app, "demo").register()
    other = Client(app, "outsider")
    data = {
        "identifier": a.login,
        "password": secrets.token_hex(10),
        "code": a.codes[0],
    }
    other.api("auth/recovery/confirm", **data)
    other.api("auth/recovery/confirm", 400, **data)
    a.get("account", 401)
    for _ in range(8):
        other.api("auth/login", 401, identifier=a.login, password="wrong")
    other.api("auth/login", 429, identifier=a.login, password="wrong")
    assert a.codes[0] not in str(list(db.iterdump()))
    assert a.password not in str(list(db.iterdump()))


@pytest.fixture
def team(app, db):
    people = [
        Client(app, name).register() for name in ["admin", "coord", "provider", "other"]
    ]
    with db:
        execute("UPDATE users SET is_admin=1 WHERE id=1")
        for name in ("east", "west"):
            execute(
                "INSERT INTO communities(public_id,name_en,name_ne,district) VALUES(?,?,?,?)",
                name,
                name,
                name,
                "Demo",
            )
        execute(
            "INSERT INTO memberships(public_id,user_id,community_id,role,status) VALUES('local',2,1,'coordinator','active')"
        )
        execute(
            "INSERT INTO memberships(public_id,user_id,community_id,role,status) VALUES('remote',4,2,'coordinator','active')"
        )
    return people


def test_recovery_approval_and_expiry(team, db):
    admin, coord, a, other = team
    other.api("auth/recovery/request", 202, identifier=a.login)
    public = admin.get("admin/users")["requests"][0]["public_id"]
    path = "admin/recovery/" + public + "/authorize"
    coord.api(path, 403)
    code = admin.api(
        path, current_password=admin.password, evidence_reference="fixture"
    )["code"]
    with db:
        execute("UPDATE recovery_requests SET expires_at=?", now() - 1)
    other.api(
        "auth/recovery/confirm",
        400,
        identifier=a.login,
        password=other.password,
        code=code,
    )
    other.api("auth/recovery/request", 202, identifier=a.login)
    public = admin.get("admin/users")["requests"][0]["public_id"]
    code = admin.api(
        "admin/recovery/" + public + "/authorize",
        current_password=admin.password,
        evidence_reference="fixture",
    )["code"]
    other.api(
        "auth/recovery/confirm", identifier=a.login, password=other.password, code=code
    )
    a.get("account", 401)
    a.password = other.password
    a.sign_in()


def verified(coord, user):
    public = user.api(
        "providers/apply", 201, display_name="Provider", community="east", consent=True
    )["public_id"]
    coord.api(f"providers/{public}/verify")
    return f"providers/{public}"


def test_scope_and_revocation(team, db):
    admin, coord, user, other = team
    personal = user.get("account")
    other.get("account/" + user.public, 404)
    other.api(
        "account",
        400,
        "PATCH",
        public_id=user.public,
        display_name="Denied",
        preferred_language="ne",
    )
    assert other.get("account?public_id=" + user.public)["public_id"] == other.public
    assert user.get("account") == personal
    path = verified(coord, user)
    before = list(db.execute("SELECT * FROM providers"))
    for client in (other, coord):
        client.get(path, 403)
        client.api(path, 403, "PATCH", display_name="Denied")
    other.get("providers?community=east", 403)
    other.get("audit-events?community=east", 403)
    coord.get("admin/users", 403)
    assert list(db.execute("SELECT * FROM providers")) == before
    grant = {
        "current_password": user.password,
        "permission": "profile",
        "consent_reference": "fixture",
    }
    user.api(path + "/delegations", 403, membership="remote", **grant)
    delegation = user.api(path + "/delegations", 201, membership="local", **grant)[
        "public_id"
    ]
    coord.api(path, method="PATCH", display_name="Changed")
    user.api("delegations/" + delegation, method="DELETE")
    coord.api(path, 403, "PATCH", display_name="Denied")
    assert user.get(path)["display_name"] == "Changed"
    user.api(path + "/delegations", 201, membership="local", **grant)
    with db:
        execute(
            "UPDATE delegations SET granted_at=?,expires_at=?", (now() - 300), now() - 1
        )
    coord.get(path, 403)
    user.api(path + "/delegations", 201, membership="local", **grant)
    admin.api("memberships/local/revoke", current_password=admin.password)
    coord.get(path, 403)
    coord.get("providers?community=east", 403)
    member = user.get("account/memberships")["memberships"][0]
    admin.api(
        "memberships/" + member["public_id"] + "/revoke",
        current_password=admin.password,
    )
    user.get(path, 403)
    user.get("account")


def test_household_and_assisted_provider(team, db):
    admin, coord, user, other = team
    public = coord.api(
        "providers",
        201,
        community="east",
        display_name="Assisted",
        consent_reference="demo",
    )["public_id"]
    path = "providers/" + public
    coord.api(path + "/verify")
    assert one("SELECT owner_user_id FROM providers")["owner_user_id"] is None
    coord.api(path + "/delegations", 403, membership="local", permission="household")
    admin.api(
        path + "/delegations",
        201,
        membership="local",
        permission="household",
        current_password=admin.password,
        consent_reference="fixture",
    )
    hid = coord.api(
        "households",
        201,
        provider=public,
        reference_label="Local",
        consent_reference="reference",
    )["public_id"]
    for actor in (other, user, admin):
        actor.get("households/" + hid, 403)
        actor.api("households/" + hid, 403, "PATCH", reference_label="Denied")
    assert coord.get("households/" + hid)["reference_label"] == "Local"
    with pytest.raises(sqlite3.IntegrityError):
        execute("UPDATE providers SET community_id=2")
    db.rollback()
    events = coord.get("audit-events?community=east")["events"]
    assert events and all(
        set(event) == {"action", "created_at", "outcome"} for event in events
    )
    assert "household.read" in str(admin.get("audit-events"))
    assert admin.password not in str(admin.get("audit-events"))


def test_invite_conflict_suspension(team, db):
    admin, coord, user, other = team
    code = admin.api(
        "admin/coordinators",
        201,
        role="coordinator",
        community="east",
        identifier=user.login,
        current_password=admin.password,
        nomination_reference="fixture",
    )["code"]
    other.api("invitations/accept", 403, code=code)
    user.api("invitations/accept", code=code)
    user.api("invitations/accept", 403, code=code)
    pid = user.api(
        "providers/apply", 201, community="east", display_name="Self", consent=True
    )["public_id"]
    user.api("providers/" + pid + "/verify", 403)
    coord.api("providers/" + pid + "/verify")
    admin.api(
        "admin/users/" + user.public + "/suspend", current_password=admin.password
    )
    user.get("account", 401)
    user.sign_in(401)
    admin.api(
        "admin/users/" + user.public + "/restore", current_password=admin.password
    )
    user.get("account", 401)
    user.sign_in()


def test_timers_provider_invite_and_closure(team, db, app):
    admin, coord, user, _other = team
    for actor, seconds in [(admin, 900), (coord, 1800), (user, 3600)]:
        with db:
            execute(
                "UPDATE sessions SET last_seen=? WHERE user_id=(SELECT id FROM users WHERE public_id=?)",
                now() - seconds,
                actor.public,
            )
        actor.get("health")
        actor.get("auth/me", 401)
        actor.sign_in()
    code = coord.api(
        "invitations",
        201,
        identifier=user.login,
        community="east",
        role="provider",
        current_password=coord.password,
    )["code"]
    user.api("invitations/accept", code=code)
    p = user.get("account")["providers"][0]
    path = "providers/" + p["public_id"]
    user.get(path, 403)
    coord.api(path + "/verify")
    user.get(path)
    coord.api(path + "/suspend")
    user.get(path, 403)
    coord.api(path + "/restore")
    user.get(path)
    user.api("account/closure", current_password=user.password)
    user.get("account", 401)
    user.sign_in(401)
    with db:
        execute(
            "UPDATE users SET closed_at=? WHERE account_status='closed'",
            now() - 31 * 86400,
        )
    assert app.test_cli_runner().invoke(args=["cleanup-expired"]).exit_code == 0
    assert (
        one("SELECT email FROM users WHERE public_id=?", user.public)["email"] is None
    )
