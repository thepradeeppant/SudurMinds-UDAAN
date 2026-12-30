from flask import abort, g, request

from .. import bookings as b
from .. import request_workflow as workflow
from ..db import rows
from ..idempotency import once
from ..notifications import expire
from ..request_validation import points
from ..security import private
from . import api


@api.get("/coordinator/requests")
@private
def coordinator_inbox():
    expire()
    ids = rows(
        """SELECT community_id FROM memberships m JOIN communities c ON c.id=m.community_id
    WHERE user_id=? AND m.status='active' AND m.role='coordinator' AND c.status='active'""",
        g.user["id"],
    )
    if not ids:
        abort(403)
    return {
        "parts": [
            b.view(p, False)
            for m in ids
            for p in rows(
                b.PART
                + " WHERE p.community_id=? AND r.owner_id<>? ORDER BY r.updated_at DESC,p.rowid DESC",
                m["community_id"],
                g.user["id"],
            )
        ]
    }


@api.get("/coordinator/requests/<key>")
@private
def coordinator_detail(key):
    p = b.part(key, "coordinator")
    return b.view(p) | {"points": points(p["community_id"])}


@api.post("/coordinator/requests/<key>/review")
@api.post("/coordinator/requests/<key>/clarify")
@api.post("/coordinator/requests/<key>/decline")
@private
def review_request(key):
    p = b.part(key, "coordinator")
    return once(lambda: workflow.change(p, request.path.rsplit("/", 1)[1]))
