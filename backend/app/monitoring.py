"""Operational events use endpoint names, never URLs, queries, headers or bodies."""

import json
import logging
from time import monotonic

from flask import abort, g, jsonify, request


def install(app):
    if not app.config["RESTRICTED"]:
        return

    @app.before_request
    def boundary():
        g.started = monotonic()
        if (
            not request.is_secure
            or request.host_url.rstrip("/") != app.config["PUBLIC_ORIGIN"]
        ):
            abort(403)
        if request.headers.get("Origin") not in (None, app.config["PUBLIC_ORIGIN"]):
            abort(403)
        if request.path.startswith("/api/") and not request.path.startswith(
            "/api/health"
        ):
            from .operations import ready

            if not ready():
                abort(503)

    @app.errorhandler(Exception)
    def failure(error):
        from werkzeug.exceptions import HTTPException

        if isinstance(error, HTTPException):
            return jsonify(error=error.name), error.code
        return jsonify(error="Internal error"), 500

    @app.after_request
    def audit(response):
        response.headers.update(
            {
                "Referrer-Policy": "no-referrer",
                "X-Frame-Options": "DENY",
                "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
                "Strict-Transport-Security": "max-age=86400",
            }
        )
        logging.getLogger("sajha.ops").info(
            json.dumps(
                {
                    "endpoint": request.endpoint or "unknown",
                    "status": response.status_code,
                    "ms": round(
                        (monotonic() - getattr(g, "started", monotonic())) * 1000
                    ),
                    "busy_retries": g.get("busy_retries", 0),
                }
            )
        )
        return response
