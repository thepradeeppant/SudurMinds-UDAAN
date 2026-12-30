from flask import request

from .. import reservations
from ..allocation_validation import get
from ..allocation_workflow import local, receipt, summary, validate
from ..idempotency import once
from ..rotation import policy
from ..security import private
from ..validation import fields, text
from . import api


@api.get("/allocations/<key>/reservations")
@private
def get_holds(key):
    _, p = local(key)
    return {"reservations": summary(p)["held"]}


@api.post("/reservations/<key>/extend")
@api.post("/reservations/<key>/release")
@private
def edit_hold(key):
    r = get("reservations", key)
    a, p = local(r["allocation_id"])

    def apply():
        fields("version", "part_version", "note")
        validate(a, p)
        reason = text("note", 300)
        if request.path.endswith("/extend"):
            reservations.extend(r, policy(p["community_id"])["extension_hours"], reason)
        else:
            reservations.release(a["id"], key, reason)
        return receipt(a, p)

    return once(apply)
