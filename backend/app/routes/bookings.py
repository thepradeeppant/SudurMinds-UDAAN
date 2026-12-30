from flask import g, request

from .. import bookings as b
from .. import request_workflow as workflow
from ..db import rows
from ..idempotency import once
from ..notifications import expire
from ..request_validation import options
from ..security import private
from ..validation import fields
from . import api


@api.get("/requests/options")
@private
def request_options():
    return options()


@api.post("/requests/preview")
@private
def request_preview():
    fields("draft")
    return b.prepare()[0]


@api.post("/requests")
@private
def submit_request():
    return once(b.submit), 201


@api.get("/requests")
@private
def my_requests():
    expire()
    return {
        "requests": [
            b.parent(r, False)
            for r in rows(
                "SELECT * FROM booking_requests WHERE owner_id=? ORDER BY updated_at DESC,rowid DESC",
                g.user["id"],
            )
        ]
    }


@api.get("/requests/<key>")
@private
def my_request(key):
    return b.parent(b.owned(key))


@api.post("/requests/<key>/amend")
@api.post("/requests/<key>/cancel")
@private
def update_request(key):
    r = b.owned(key)
    return once(
        lambda: (
            workflow.cancel_all(r) if request.path.endswith("/cancel") else b.submit(r)
        )
    )


@api.post("/request-parts/<key>/cancel")
@api.post("/request-parts/<key>/requote")
@private
def change_part(key):
    p = b.part(key, "traveller")
    return once(lambda: workflow.change(p, request.path.rsplit("/", 1)[1]))


@api.get("/request-parts/<key>/history")
@private
def request_history(key):
    return b.history(b.part(key))


@api.route("/request-parts/<key>/comments", methods=["GET", "POST"])
@private
def request_comments(key):
    p = b.part(key)
    if request.method == "POST":
        return once(lambda: workflow.comment(p))
    return {"comments": b.comments(p)}
