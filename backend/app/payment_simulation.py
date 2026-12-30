from flask import abort, current_app

from .provenance import origin


def enabled():
    return origin() == "fictional" and current_app.config["PAYMENT_SIMULATION_ENABLED"]


def check(method):
    if method == "simulated" and not enabled():
        abort(403)
