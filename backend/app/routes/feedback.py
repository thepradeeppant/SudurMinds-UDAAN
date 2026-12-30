from flask import abort, g

from .. import feedback as f
from ..db import one
from ..idempotency import once
from ..security import private
from ..workflow_validation import get
from . import api


@api.post("/feedback")
@private
def add_feedback():
    key = g.data.get("part")
    if not isinstance(key, str):
        abort(400)
    w = get(key, "traveller")
    return once(lambda: f.save(w))


@api.patch("/feedback/<key>")
@private
def edit_feedback(key):
    old = one(
        "SELECT * FROM visitor_feedback WHERE id=? AND author=?", key, g.user["id"]
    )
    if not old:
        abort(404)
    w = get(old["part_id"], "traveller")
    return once(lambda: f.save(w, old))


@api.get("/public/communities/<key>/feedback")
def public_reviews(key):
    return f.public(key)
