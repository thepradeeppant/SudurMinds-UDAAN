import os
import tempfile
from pathlib import Path

from dotenv import dotenv_values

BACKEND = Path(__file__).resolve().parents[1]


def configure(app):
    # Tests never read the laptop's .env. The process environment takes priority.
    settings = {}
    if os.getenv("APP_ENV") != "testing":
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
    app.config.update(
        APP_ENV=mode, TESTING=mode == "testing", DATABASE=path, SECRET_KEY=key
    )
