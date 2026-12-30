from flask import abort, g

from ..fulfilment import act
from ..idempotency import once
from ..security import private
from ..workflow_validation import assignment, authorize
from . import api


@api.post("/fulfilment/<key>/<op>")
@private
def update_item(key, op):
    i, w = assignment(key)
    if op == "receive":
        role = "traveller" if w["owner_id"] == g.user["id"] else "coordinator"
    elif op in ("deliver", "withdraw", "report-absence"):
        role = "provider" if i["owner_user_id"] == g.user["id"] else "assisted"
    else:
        abort(404)
    auth = authorize(i, w, role)
    return once(lambda: act(i, w, op, auth))
