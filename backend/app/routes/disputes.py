from flask import abort, g, request

from .. import disputes as d
from ..db import one
from ..idempotency import once
from ..security import private
from ..workflow_validation import assignment
from . import api


@api.route("/disputes", methods=["GET", "POST"])
@private
def disputes():
    if request.method == "GET":
        return {"items": d.visible()}
    key = g.data.get("item")
    if not isinstance(key, str):
        abort(400)
    i, w = assignment(key)
    role = d.access(i, w)

    def submit():
        g.data.pop("item")
        return d.open_case(i, w, role)

    return once(submit)


@api.post("/disputes/<key>/resolve")
@private
def resolve_dispute(key):
    row = one("SELECT * FROM booking_disputes WHERE id=?", key)
    if not row:
        abort(404)
    i, w = assignment(row["item_id"])
    if not d.resolver(row, i, w):
        d.access(i, w)
    return once(lambda: d.decide(row, i, w))
