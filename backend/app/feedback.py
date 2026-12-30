import json

from flask import abort, g

from . import publication as pub
from .db import execute, rows, uid
from .security import now
from .validation import fields
from .workflow_validation import current, receipt

TAGS = ("welcoming", "value", "organized", "authentic", "accessible")


def eligible(w):
    if w["state"] not in ("partial", "completed", "progress"):
        return []
    active = current(w)
    result = []
    for pos in sorted({x["position"] for x in active}):
        if all(
            x["state"] == "completed" and x["actual"] == x["quantity"]
            for x in active
            if x["position"] == pos
        ):
            result.append(pos)
    if w["state"] == "completed":
        result.append(-1)
    return result


def save(w, old=None):
    fields(
        "part", "position", "score", "comment", "tags", "publish", "version", "withdraw"
    )
    pos = old["position"] if old else g.data.get("position")
    if old:
        if old["version"] != g.data.get("version") or old["state"] == "withdrawn":
            abort(409)
        if g.data.get("withdraw") is True:
            execute(
                "UPDATE visitor_feedback SET state='withdrawn',version=version+1,comment='',tags='[]' WHERE id=?",
                old["id"],
            )
            return receipt(w)
        if now() >= old["created"] + 7 * 86400:
            abort(409)
    if type(pos) != int or pos not in eligible(w):
        abort(409)
    tags = g.data.get("tags", [])
    if (
        not isinstance(tags, list)
        or any(k not in TAGS for k in tags)
        or len(set(tags)) != len(tags)
    ):
        abort(400)
    values = (
        pub.number(g.data.get("score"), 1, 5),
        pub.clean(g.data.get("comment", ""), 400),
        json.dumps(tags),
        "pending" if g.data.get("publish") is True else "private",
    )
    if old:
        key = old["id"]
        execute(
            "UPDATE visitor_feedback SET score=?,comment=?,tags=?,state=?,version=version+1 WHERE id=?",
            *values,
            key,
        )
    else:
        key = uid()
        execute(
            "INSERT INTO visitor_feedback VALUES(?,?,?,?,?,?,?,?,?,1,?)",
            key,
            w["part_id"],
            w["cycle"],
            pos,
            g.user["id"],
            *values,
            now(),
        )
    return receipt(w) | {"id": key}


def public(key):
    rec = pub.gate(key)
    if rec["kind"] != "community" or not pub.visible(rec):
        abort(404)
    entries = rows(
        """SELECT f.score,f.comment,f.tags FROM visitor_feedback f JOIN request_parts p ON p.id=f.part_id
        JOIN booking_workflows w ON p.id=w.part_id AND w.cycle=f.cycle
        WHERE p.community_id=? AND f.state='approved' AND w.state IN ('partial','progress','completed')
        ORDER BY f.created DESC""",
        rec["community_id"],
    )
    for x in entries:
        x["tags"] = json.loads(x["tags"])
    return {
        "items": entries,
        "count": len(entries),
        "average": round(sum(x["score"] for x in entries) / len(entries), 1)
        if len(entries) >= 3
        else None,
    }
