import logging
import secrets

from backend.app import create_app
from backend.app.db import get_db
from backend.app.migrations import upgrade
from backend.app.operations import alarms


def test_restricted(tmp_path, monkeypatch, caplog):
    caplog.set_level(logging.INFO, logger="sajha.ops")
    for mode in ("production", "staging"):
        path = tmp_path / (mode + ".sqlite3")
        origin = "https://" + mode + ".example.invalid"
        for k, v in {
            "APP_ENV": mode,
            "SQLITE_DATABASE_PATH": str(path),
            "SECRET_KEY": secrets.token_urlsafe(36),
            "PUBLIC_ORIGIN": origin,
            "FLASK_DEBUG": "0",
            "PAYMENT_SIMULATION_ENABLED": "true",
            "EXTERNAL_DELIVERY_MODE": "simulated",
            "PILOT_IMPORT_ENABLED": "true",
        }.items():
            monkeypatch.setenv(k, v)
        app = create_app()
        assert not app.debug and not app.config["PAYMENT_RECORDING_ENABLED"]
        assert (
            not app.config["PAYMENT_SIMULATION_ENABLED"]
            and app.config["EXTERNAL_DELIVERY_MODE"] == "disabled"
        )
        assert not app.config["PILOT_IMPORT_ENABLED"]
        client = app.test_client()
        assert client.get("/api/health/ready", base_url=origin).status_code == 503
        assert not path.exists()
        with app.app_context():
            upgrade()
        assert client.get("/api/health/ready", base_url=origin).status_code == 200
        assert client.get("/api/health/live", base_url=origin).status_code == 200
        assert (
            client.get(
                "/api/health", base_url=origin.replace("https", "http")
            ).status_code
            == 403
        )
        assert client.get(
            "/api/health", base_url="https://elsewhere.invalid"
        ).status_code in (400, 403)
        assert client.get("/api/account", base_url=origin).status_code == 401
        assert client.get("/api/public/listings", base_url=origin).json["total"] == 0
        assert (
            client.get("/api/public/communities", base_url=origin).json["communities"]
            == []
        )
        assert (
            client.get("/api/discovery/options", base_url=origin).json["mode"]
            == "browse"
        )
        assert (
            client.get("/api/planner/options", base_url=origin).json["sample"] is None
        )
        assert (
            client.get(
                "/api/auth/csrf",
                base_url=origin,
                headers={"Origin": "https://other.invalid"},
            ).status_code
            == 403
        )
        r = client.get("/api/auth/csrf?secret=private-canary", base_url=origin)
        assert (
            "Secure" in r.headers["Set-Cookie"]
            and "frame-ancestors" in r.headers["Content-Security-Policy"]
        )
        assert (
            client.post(
                "/api/auth/login",
                base_url=origin,
                json={"x": "x" * 17000},
                headers={"X-CSRF-Token": r.json["csrf"]},
            ).status_code
            == 413
        )
        assert "private-canary" not in caplog.text and r.json["csrf"] not in caplog.text
        assert app.test_cli_runner().invoke(args=["seed-region-demo"]).exit_code != 0
        with app.app_context():
            db = get_db()
            with db:
                db.execute(
                    "INSERT INTO data_provenance VALUES('fixture','fictional','demo',1)"
                )
            assert (
                client.get("/api/public/listings", base_url=origin).status_code == 503
            )
            with db:
                db.execute("DELETE FROM data_provenance WHERE id='fixture'")
            with db:
                db.execute("DELETE FROM schema_migrations WHERE name LIKE '016%'")
        assert client.get("/api/health/ready", base_url=origin).status_code == 503
    assert alarms(3, 90, 27) == ["readiness", "disk-critical", "backup-overdue"]
    assert alarms(2, 80, 26) == ["disk-warning"]
    assert not alarms(0, 50, 1)
