from flask import abort, g

from .db import one
from .permissions import membership
from .publication import active
from .security import now


def local(x, user=None):
    user = user or g.user["id"]
    return user != x["organizer"] and bool(
        membership(x["community"], "coordinator", user)
    )


def collector(shares, user=None):
    user = user or g.user["id"]
    return bool(
        shares
        and local(shares[0], user)
        and all(user == x["collector"] and user != x["owner_user_id"] for x in shares)
    )


def financial_access(x, user=None):
    user = user or g.user["id"]
    p = one("SELECT * FROM providers WHERE id=?", x["provider"])
    if not active(p) or user == x["organizer"]:
        return None
    if user == p["owner_user_id"]:
        return "owner"
    m = membership(x["community"], "coordinator", user)
    if m and not p["owner_user_id"]:
        grant = one(
            """SELECT id FROM financial_delegations WHERE member=? AND provider=? AND revoked IS NULL AND expires>?""",
            m["id"],
            x["provider"],
            now(),
        )
        return grant and grant["id"]
    return None


def independent(items, actor):
    user = g.user["id"]
    return bool(
        items
        and user != actor
        and (local(items[0]) or g.user["is_admin"])
        and all(user not in (x["organizer"], x["owner_user_id"]) for x in items)
    )


def require(allowed):
    if not allowed:
        abort(403)
