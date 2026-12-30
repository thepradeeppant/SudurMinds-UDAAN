import json

from flask import abort, g

from .allocation_validation import get, independent, reviewed
from .audit import audit
from .db import execute, one, rows, uid
from .permissions import coordinator
from .publication import number
from .validation import fields


def policy(cid):
    r = one(
        "SELECT * FROM allocation_policies WHERE community_id=? AND state='approved'",
        cid,
    )
    return r and {"id": r["id"], "version": r["version"], **json.loads(r["rules"])}


def propose(cid):
    fields("hold_hours", "extension_hours", "order")
    coordinator(cid)
    if one(
        "SELECT 1 FROM allocation_policies WHERE community_id=? AND state='pending'",
        cid,
    ):
        abort(409)
    order = g.data.get("order", [])
    entries = rows(
        """SELECT DISTINCT p.public_id FROM rotation_entries e JOIN providers p ON p.id=e.provider_id WHERE e.community_id=?""",
        cid,
    )
    if (
        not isinstance(order, list)
        or any(not isinstance(k, str) for k in order)
        or len(set(order)) != len(order)
        or set(order) - {x["public_id"] for x in entries}
    ):
        abort(400)
    rules = {
        "hold_hours": number(g.data.get("hold_hours", 24), 1, 24),
        "extension_hours": number(g.data.get("extension_hours", 24), 1, 24),
        "order": order,
    }
    key = uid()
    execute(
        """INSERT INTO allocation_policies(id,community_id,version,author,state,rules)
          SELECT ?,?,coalesce(max(version),0)+1,?,'pending',? FROM allocation_policies WHERE community_id=?""",
        key,
        cid,
        g.user["id"],
        json.dumps(rules),
        cid,
    )
    audit("policy.propose", key, cid)
    return {"id": key}


def decide(key):
    fields("approve")
    r = get("allocation_policies", key)
    cid = r["community_id"]
    independent(cid, r["author"])
    if r["state"] != "pending":
        abort(409)
    result = reviewed()
    if result == "approved":
        execute(
            "UPDATE allocation_policies SET state='replaced' WHERE community_id=? AND state='approved'",
            cid,
        )
        execute(
            "UPDATE rotation_entries SET position=id+1000000 WHERE community_id=?", cid
        )
        for pos, public in enumerate(json.loads(r["rules"])["order"]):
            execute(
                "UPDATE rotation_entries SET position=? WHERE community_id=? AND provider_id=(SELECT id FROM providers WHERE public_id=?)",
                pos,
                cid,
                public,
            )
    execute("UPDATE allocation_policies SET state=? WHERE id=?", result, key)
    execute(
        "INSERT INTO policy_reviews(policy_id,reviewer,decision) VALUES(?,?,?)",
        key,
        g.user["id"],
        result,
    )
    audit("policy." + result, key, cid)
    return {"state": result}


def queue(cid):
    return rows(
        """SELECT s.name specification,p.public_id,p.display_name,e.position,e.last_turn
      FROM rotation_entries e JOIN providers p ON p.id=e.provider_id JOIN offering_specifications s ON s.id=e.specification
      WHERE e.community_id=? ORDER BY s.name,e.last_turn,e.position,p.public_id""",
        cid,
    )


def advance(a):
    entry = one(
        "SELECT id FROM rotation_entries WHERE specification=? AND provider_id=?",
        a["specification"],
        a["provider_id"],
    )
    event = execute(
        "INSERT INTO rotation_events(entry_id,assignment_id) VALUES(?,?)",
        entry["id"],
        a["assignment_id"],
    ).lastrowid
    execute("UPDATE rotation_entries SET last_turn=? WHERE id=?", event, entry["id"])
