import os
import tempfile
from pathlib import Path

from dotenv import dotenv_values

BACKEND = Path(__file__).resolve().parents[1]


def configure(app):
    # Tests never read the laptop's .env. The process environment takes priority.
    settings = {}
    if os.getenv("APP_ENV","development") in ("development","demo"):
        settings.update(dotenv_values(BACKEND.parent / ".env"))
    settings.update(os.environ)
    mode = settings.get("APP_ENV", "development")
    if mode not in {"development", "testing", "staging", "production", "demo"}:
        raise ValueError("Unknown APP_ENV")

    key = settings.get("SECRET_KEY")
    raw_path = settings.get("SQLITE_DATABASE_PATH")
    if mode == "testing":
        if raw_path:
            raise ValueError("Testing does not accept a database path")
        # Keep the directory alive for exactly this app's lifetime.
        temp = tempfile.TemporaryDirectory(prefix="sajha-test-")
        app.extensions["test_directory"] = temp
        path = Path(temp.name) / "testing.sqlite3"
    else:
        if mode in {"production", "staging"}:
            if not key or not raw_path or settings.get("FLASK_DEBUG", "0") != "0":
                raise ValueError("Require a secret, explicit database and debug off")
            if not Path(raw_path).is_absolute():
                raise ValueError("Use an absolute database path")
        path = (BACKEND / (raw_path or f"instance/{mode}.sqlite3")).resolve()
        if path.name != f"{mode}.sqlite3" or (
            path.exists() and path.stat().st_nlink > 1
        ):
            raise ValueError("Use a separate database named for this environment")
    restricted=mode in ("production","staging")
    if restricted and os.getenv("APP_ENV")!=mode:
        raise ValueError("Inject the environment in the service configuration")
    origin=settings.get("PUBLIC_ORIGIN","")
    if restricted:
        from urllib.parse import urlsplit
        parsed=urlsplit(origin)
        if len(key.strip())<32 or not parsed.hostname or parsed.username is not None or origin!="https://"+parsed.netloc or parsed.port==0:
            raise ValueError("Set a dedicated HTTPS origin and environment secret")
    app.config.update(
        RESTRICTED=restricted,
        LOCAL_PORT=int(settings.get("SAJHA_PORT","8080")),
        PUBLIC_ORIGIN=origin,
        TRUSTED_HOSTS=[parsed.hostname] if restricted else None,
        DEBUG=False,
        ROUTING_MODE="demo"
        if mode in ("demo", "testing")
        else settings.get("ROUTING_MODE", "browse"),
        ROUTING_PROVIDER=settings.get("ROUTING_PROVIDER", "none"),
        ROUTING_API_KEY=settings.get("ROUTING_API_KEY", ""),
        EXTERNAL_ROUTING_ENABLED=settings.get("EXTERNAL_ROUTING_ENABLED", "false")
        == "true",
        EXTERNAL_GEOCODING_ENABLED=False,
        ROUTING_TIMEOUT_SECONDS=max(
            1, min(int(settings.get("ROUTING_TIMEOUT_SECONDS", "8")), 15)
        ),
        ROUTING_MAX_STOPS=max(1, min(int(settings.get("ROUTING_MAX_STOPS", "3")), 3)),
        APP_ENV=mode,
        PAYMENT_RECORDING_ENABLED=mode in ("testing","demo","development") and settings.get("PAYMENT_RECORDING_ENABLED","true")=="true",
        PAYMENT_SIMULATION_ENABLED=mode in ("testing","demo") and settings.get("PAYMENT_SIMULATION_ENABLED","false")=="true",
        PAYMENT_GATEWAY="disabled",
        FINANCIAL_RETENTION_MONTHS=max(1,int(settings.get("FINANCIAL_RETENTION_MONTHS","12"))),
        REPORT_PRIVACY_THRESHOLD=max(5,int(settings.get("REPORT_PRIVACY_THRESHOLD","5"))),
        REPORT_EXPORT_ENABLED=settings.get("REPORT_EXPORT_ENABLED","true")=="true",
        PILOT_IMPORT_ENABLED=False,
        IMPACT_PUBLICATION_ENABLED=mode in ("demo","testing") and settings.get("IMPACT_PUBLICATION_ENABLED","false")=="true",
        WORKFLOW_NOTIFICATIONS_ENABLED=settings.get("WORKFLOW_NOTIFICATIONS_ENABLED","true")=="true",
        EXTERNAL_DELIVERY_MODE="simulated" if mode in ("demo","testing") and settings.get("EXTERNAL_DELIVERY_MODE")=="simulated" else "disabled",
        WORKFLOW_POLL_SECONDS=max(15,min(300,int(settings.get("WORKFLOW_POLL_SECONDS","60")))),
        NOTIFICATION_RETRY_LIMIT=max(0,min(3,int(settings.get("NOTIFICATION_RETRY_LIMIT","3")))),
        TESTING=mode == "testing",
        DATABASE=path,
        SECRET_KEY=key,
    )
