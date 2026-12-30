from flask import abort, g

from . import reservations
from .db import execute, one
from .publication import clean, number
from .security import now
from .validation import choice, text
from .workflow_history import event
from .workflow_validation import WAIT, current, receipt, version


def evidence(authority, i):
    if authority == "owner":
        return
    stamp = number(g.data.get("responded"), i["created_at"], now())
    execute(
        "INSERT INTO assisted_response_evidence VALUES(?,?,?,?,?,?)",
        i["id"],
        authority,
        choice("channel", ("phone", "person")),
        text("reference", 80),
        stamp,
        clean(g.data.get("note", ""), 160),
    )


def respond(i, w, auth):
    extra = [] if auth == "owner" else ["channel", "reference", "responded", "note"]
    version(w, "accept", "reason", *extra)
    if (
        w["state"] not in WAIT
        or i["state"] != "offered"
        or now() >= min(i["expires_at"], w["deadline"])
    ):
        abort(409)
    accepted = g.data.get("accept")
    if type(accepted) != bool:
        abort(400)
    reason = (
        ""
        if accepted
        else choice("reason", ("capacity", "unavailable", "requirements", "other"))
    )
    reservations.respond(i["id"], accepted)
    execute(
        "INSERT INTO provider_responses VALUES(?,?,?,?,?,?)",
        i["id"],
        g.user["id"],
        accepted,
        reason,
        w["version"],
        now(),
    )
    evidence(auth, i)
    execute(
        "UPDATE workflow_items SET state=? WHERE id=?",
        "accepted" if accepted else "declined",
        i["id"],
    )
    state = w["state"]
    if not accepted:
        state = "reallocate"
    elif (
        all(x["state"] == "accepted" for x in current(w))
        and one("SELECT state FROM allocations WHERE id=?", w["allocation_id"])["state"]
        == "committed"
    ):
        state = "verification"
    event(w, "accepted" if accepted else "declined", state, i["id"], reason, auth)
    return receipt(w)
