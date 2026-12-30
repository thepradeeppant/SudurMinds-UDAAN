from flask import abort, current_app, g, request

from .. import workflows as wf
from ..db import rows
from ..idempotency import once
from ..security import now, private
from ..workflow_validation import WORK, allowed_work, current, get
from . import api


@api.get("/trips")
@api.get("/coordinator/operations")
@private
def trip_list():
    local = request.path.endswith("operations")
    if local and not any(
        m["status"] == "active"
        for m in rows(
            "SELECT status FROM memberships WHERE role='coordinator' AND user_id=?",
            g.user["id"],
        )
    ):
        abort(403)
    result = [
        wf.basic(w) | {"items": [wf.pick(i, "state start_at") for i in current(w)]}
        for w in rows(WORK + " ORDER BY w.starts,w.part_id")
        if (allowed_work(w) if local else w["owner_id"] == g.user["id"])
    ]
    return {
        "now": now(),
        "items": result,
        "poll": current_app.config["WORKFLOW_POLL_SECONDS"],
    }


@api.get("/trips/<key>")
@api.get("/workflows/<key>")
@private
def trip(key):
    local = "/workflows/" in request.path
    return wf.detail(get(key, "coordinator" if local else "traveller"), local)


@api.post("/trips/<key>/<op>")
@api.post("/workflows/<key>/<op>")
@private
def trip_action(key, op):
    local = "/workflows/" in request.path
    if op not in (
        ("verify", "no-show", "suspend", "resume", "cancel")
        if local
        else ("consent", "reconfirm", "cancel", "changes")
    ):
        abort(404)
    role = "coordinator" if local else "traveller"
    w = get(key, role)
    return once(lambda: wf.action(w, op, role))
