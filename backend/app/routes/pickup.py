from flask import abort

from .. import pickup
from ..idempotency import once
from ..security import private
from ..workflow_validation import get
from . import api


@api.post("/pickup/<key>/<op>")
@private
def collect(key, op):
    if op == "issue":
        w = get(key, "traveller")
        return pickup.reveal(once(lambda: pickup.issue(w)))
    if op == "verify":
        w = get(key, "coordinator")
        return once(lambda: pickup.verify(w))
    abort(404)
