from flask import abort, current_app, g, request

from ..db import rows
from ..idempotency import once
from ..provider_responses import respond
from ..publication import active
from ..security import now, private
from ..workflow_validation import ITEM, assignment, authorize, find
from ..workflows import provider_task
from . import api


@api.get("/provider/tasks")
@private
def provider_tasks():
    providers = [
        p
        for p in rows("SELECT * FROM providers WHERE owner_user_id=?", g.user["id"])
        if active(p)
    ]
    if not providers:
        abort(403)
    data = []
    for p in providers:
        for i in rows(ITEM + " WHERE i.provider_id=? ORDER BY r.start_at", p["id"]):
            w = find(i["part_id"])
            if w["owner_id"] != g.user["id"] and i["cycle"] == w["cycle"]:
                data.append(provider_task(i, w))
    return {
        "now": now(),
        "items": data,
        "poll": current_app.config["WORKFLOW_POLL_SECONDS"],
    }


@api.get("/provider/tasks/<key>")
@private
def provider_job(key):
    i, w = assignment(key)
    authorize(i, w, "provider")
    return provider_task(i, w)


@api.post("/provider/tasks/<key>/respond")
@api.post("/coordinator/tasks/<key>/assisted-response")
@private
def answer_job(key):
    i, w = assignment(key)
    auth = authorize(
        i, w, "assisted" if request.path.endswith("/assisted-response") else "provider"
    )
    return once(lambda: respond(i, w, auth))
