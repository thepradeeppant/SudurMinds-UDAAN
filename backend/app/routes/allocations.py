from flask import request

from .. import allocation_workflow as wf
from .. import bookings
from ..allocation_validation import get, independent
from ..idempotency import once
from ..security import private
from . import api


@api.get("/coordinator/requests/<key>/allocation")
@private
def allocation_detail(key):
    return wf.summary(bookings.part(key, "coordinator"))


@api.post("/coordinator/requests/<key>/allocation/preview")
@api.post("/coordinator/requests/<key>/allocation/match")
@private
def allocation_start(key):
    p = bookings.part(key, "coordinator")
    return once(lambda: wf.start(p, request.path.rsplit("/", 1)[1]))


@api.get("/allocations/<key>/history")
@private
def allocation_log(key):
    a, _ = wf.local(key)
    return {"events": wf.timeline(a["id"])}


@api.post("/allocations/<key>/recalculate")
@api.post("/allocations/<key>/approve")
@api.post("/allocations/<key>/override")
@api.post("/allocations/<key>/release")
@api.post("/allocations/<key>/requote")
@private
def allocation_action(key):
    a, p = wf.local(key)
    return once(lambda: wf.modify(a, p, request.path.rsplit("/", 1)[1]))


@api.post("/allocation-overrides/<key>/review")
@private
def override_decision(key):
    row = get("allocation_overrides", key)
    a = get("allocations", row["allocation_id"])
    p = wf.one(bookings.PART + " WHERE p.id=?", a["part_id"])
    independent(p["community_id"], row["actor"])
    return once(lambda: wf.review_override(row, a, p) | {"_parent": p["request_id"]})
