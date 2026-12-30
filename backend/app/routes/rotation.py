import json

from flask import g, request

from .. import rotation
from ..db import one, rows
from ..permissions import community, coordinator
from ..publication import reviewer
from ..security import private
from . import api


@api.route("/communities/<key>/allocation-policy", methods=["GET", "POST"])
@private
def policies(key):
    cid = community(key)
    reviewer(cid)
    if request.method == "POST":
        return rotation.propose(cid)
    pending = one(
        "SELECT id,rules,author<>? independent FROM allocation_policies WHERE community_id=? AND state='pending'",
        g.user["id"],
        cid,
    )
    if pending:
        pending["rules"] = json.loads(pending["rules"])
        pending["names"] = [
            one(
                "SELECT display_name FROM providers WHERE public_id=? AND community_id=?",
                k,
                cid,
            )["display_name"]
            for k in pending["rules"]["order"]
        ]
    exceptions = rows(
        """SELECT o.id,o.reason,o.note,o.actor<>? independent,pr.display_name provider,
          json_extract(o.change,'$.quantity') quantity FROM allocation_overrides o
          JOIN publication_permissions l ON l.public_id=json_extract(o.change,'$.listing')
          JOIN providers pr ON pr.id=l.provider_id
          JOIN allocations a ON a.id=o.allocation_id JOIN request_parts p ON p.id=a.part_id
          WHERE p.community_id=? AND o.state='pending' AND o.version=a.version""",
        g.user["id"],
        cid,
    )
    return {
        "policy": rotation.policy(cid),
        "pending": pending,
        "exceptions": exceptions,
    }


@api.post("/allocation-policies/<key>/review")
@private
def review_policy(key):
    return rotation.decide(key)


@api.get("/communities/<key>/rotation")
@private
def rotation_queue(key):
    cid = community(key)
    coordinator(cid)
    return {"queue": rotation.queue(cid)}
