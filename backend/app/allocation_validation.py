"""Shared validation for the allocation boundary."""

from flask import abort, g

from .db import one
from .permissions import coordinator
from .publication import number
from .security import now


def get(table, key):
    if not isinstance(key, str):
        abort(400)
    obj = one(f"SELECT * FROM {table} WHERE id=?", key)
    if not obj:
        abort(404)
    return obj


def version(row):
    if number(g.data.get("version"), 0) != row["version"]:
        abort(409)


def independent(cid, author):
    if author == g.user["id"]:
        abort(403)
    if not g.user["is_admin"]:
        coordinator(cid)


def reviewed():
    if type(g.data.get("approve")) != bool:
        abort(400)
    return "approved" if g.data["approve"] else "rejected"


def active_clause(alias="r"):
    return f"({alias}.state='committed' OR ({alias}.state='held' AND {alias}.expires_at>{now()}))"
