"""Loopback only. HTTPS termination is the responsibility of the local proxy."""

import logging
from pathlib import Path

from backend.app import create_app
from backend.app.operations import ready
from waitress import serve


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("waitress").disabled = True
    app = create_app()
    with app.app_context():
        if (
            app.testing
            or app.debug
            or not Path(app.config["DATABASE"]).is_file()
            or not ready()
        ):
            raise SystemExit("Refusing to serve an unprepared database")
    proxy = (
        {
            "trusted_proxy": "127.0.0.1",
            "trusted_proxy_headers": {"x-forwarded-for"},
            "trusted_proxy_count": 1,
        }
        if app.config["RESTRICTED"]
        else {}
    )
    serve(
        app,
        host="127.0.0.1",
        port=app.config["LOCAL_PORT"],
        threads=4,
        **proxy,
        connection_limit=80,
        channel_timeout=35,
        max_request_body_size=160000,
        max_request_header_size=16384,
        expose_tracebacks=False,
        url_scheme="https" if app.config["RESTRICTED"] else "http",
        clear_untrusted_proxy_headers=True,
    )


if __name__ == "__main__":
    main()
