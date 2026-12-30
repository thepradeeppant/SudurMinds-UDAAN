from flask import g, request

from .. import itineraries as plans
from ..db import execute, rows
from ..security import now, private
from ..validation import fields
from . import api

PAYLOAD = ("name", "preferences", "expenses", "items", "estimate")


@api.route("/itineraries", methods=["GET", "POST"])
@private
def itineraries():
    if request.method == "POST":
        fields(*PAYLOAD)
        return plans.save(), 201
    result = []
    for row in rows(
        "SELECT * FROM itineraries WHERE owner_id=? AND expires_at>? ORDER BY updated_at DESC,id DESC",
        g.user["id"],
        now(),
    ):
        data = plans.read(row)
        result.append(
            plans.metadata(row)
            | {"changed": data["changed"], "issues": data["plan"]["issues"]}
        )
    return {"itineraries": result}


@api.route("/itineraries/<key>", methods=["GET", "PATCH", "DELETE"])
@api.post("/itineraries/<key>/revalidate")
@api.post("/itineraries/<key>/acknowledge")
@private
def itinerary(key):
    row = plans.owned(key)
    if request.method == "DELETE":
        fields("version")
        plans.check(row)
        execute("DELETE FROM itineraries WHERE id=?", row["id"])
        return {"ok": True}
    ack = request.method == "POST" and request.path.endswith("/acknowledge")
    if request.method == "PATCH" or ack:
        fields(*PAYLOAD, "version", "review")
        return plans.save(row, ack)
    fields()
    return plans.read(row)
