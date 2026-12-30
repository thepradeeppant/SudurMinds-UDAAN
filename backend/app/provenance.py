from flask import abort, current_app

from .db import execute, uid


def origin():
    mode = current_app.config["APP_ENV"]
    return (
        "fictional"
        if mode in ("testing", "demo")
        else "development"
        if mode == "development"
        else "pilot"
    )


def source(name):
    key = uid()
    execute(
        "INSERT INTO data_provenance VALUES(?,?,?,?)",
        key,
        origin(),
        name,
        int(origin() != "pilot"),
    )
    return key


def rehearsal():
    if origin() != "fictional":
        abort(403)
