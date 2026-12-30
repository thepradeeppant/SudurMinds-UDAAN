import secrets

from backend.app.db import one
from backend.app.migrations import upgrade
from backend.app.security import digest


def test_operator_commands_in_disposable_copy(app):
    # Keep the testing path inside the generated private directory for every operation.
    with app.app_context():
        upgrade()
    runner = app.test_cli_runner()
    pw = secrets.token_urlsafe()
    result = runner.invoke(
        args=["create-admin"],
        input="Operator\nadmin@example.invalid\n" + pw + "\n" + pw + "\n",
    )
    assert result.exit_code == 0
    with app.app_context():
        assert one("SELECT count(*) n FROM users WHERE is_admin=1")["n"] == 1
        assert one("SELECT count(*) n FROM recovery_codes")["n"] == 6
    assert runner.invoke(args=["seed-demo"]).exit_code != 0
    app.config["APP_ENV"] = "development"
    assert runner.invoke(args=["seed-demo"]).exit_code != 0
    app.config["APP_ENV"] = "demo"
    try:
        demo = runner.invoke(args=["seed-demo"])
        assert demo.exit_code == 0
        public = app.test_client().get("/api/public/listings").json
        assert public["demo"] and public["total"] == 6
        assert runner.invoke(args=["seed-demo"]).exit_code != 0
        with app.app_context():
            assert one("SELECT count(*) n FROM communities")["n"] == 3
            assert one("SELECT count(*) n FROM users")["n"] == 10
            assert (
                one("SELECT count(*) n FROM providers WHERE owner_user_id IS NULL")["n"]
                == 3
            )
            assert one("SELECT count(DISTINCT password_hash) n FROM users")["n"] == 10
    finally:
        app.config["APP_ENV"] = "testing"


def test_real_origin_and_csrf_binding(app):
    with app.app_context():
        upgrade()
    client = app.test_client()
    anti = client.get("/api/auth/csrf").json["csrf"]
    args = {
        "json": {},
        "headers": {"X-CSRF-Token": anti, "Origin": "https://other.invalid"},
    }
    assert client.post("/api/auth/logout", **args).status_code == 403
    args["headers"]["Origin"] = "http://localhost"
    assert app.test_client().post("/api/auth/logout", **args).status_code == 403
    assert client.post("/api/auth/logout", **args).status_code == 401
    client.set_cookie("sy_session", digest("fictional"))
    assert client.post("/api/auth/logout", **args).status_code == 403
