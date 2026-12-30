"""Parent records belong to travellers. Local views are built from one part only."""

import json
import secrets

from flask import abort, g

from . import request_validation as valid
from .db import execute, one, rows, uid
from .idempotency import fingerprint
from .notifications import expire, record
from .permissions import coordinator
from .publication import gate, number, profile
from .security import now
from .validation import fields

CLOSED = ("cancelled", "declined")
PART = """SELECT p.*,r.owner_id,r.reference,r.kind FROM request_parts p
        JOIN booking_requests r ON r.id=p.request_id """


def owned(key):
    expire()
    r = one(
        "SELECT * FROM booking_requests WHERE id=? AND owner_id=?", key, g.user["id"]
    )
    if not r:
        abort(404)
    return r


def part(key, role=None):
    expire()
    p = one(PART + " WHERE p.id=?", key)
    if not p:
        abort(404)
    if p["owner_id"] == g.user["id"]:
        if role == "coordinator":
            abort(403)
        p["role"] = "traveller"
    else:
        if role == "traveller":
            abort(403)
        coordinator(p["community_id"])
        p["role"] = "coordinator"
    return p


def current(p, version=None):
    row = one(
        "SELECT * FROM request_revisions WHERE part_id=? AND version=?",
        p["id"],
        version or p["revision"],
    )
    items = rows(
        "SELECT snapshot FROM request_items WHERE revision_id=? ORDER BY position",
        row["id"],
    )
    return json.loads(row["terms"]), [json.loads(x["snapshot"]) for x in items]


def quotes(p):
    data = rows(
        """SELECT id,revision,version,terms,total,created_at,expires_at,result,decided_at
        FROM request_quotes WHERE part_id=? ORDER BY version DESC""",
        p["id"],
    )
    for q in data:
        q["terms"] = json.loads(q["terms"])
        q["items"] = [
            json.loads(i["snapshot"])
            for i in rows(
                "SELECT snapshot FROM quote_items WHERE quote_id=? ORDER BY position",
                q["id"],
            )
        ]
    return data


def history(p):
    revisions = []
    for n in range(1, p["revision"] + 1):
        terms, items = current(p, n)
        if p.get("role") == "coordinator":
            terms.pop("phone", None)
        revisions.append({"version": n, "terms": terms, "items": items})
    return {
        "revisions": revisions,
        "events": rows(
            """SELECT role,revision,event,note,created_at
        FROM request_events WHERE part_id=? ORDER BY id""",
            p["id"],
        ),
    }


def comments(p):
    return rows(
        "SELECT role,body,created_at FROM request_comments WHERE part_id=? ORDER BY rowid",
        p["id"],
    )


def amount(items):
    if all(i["cost"] is not None for i in items):
        return sum(i["cost"] for i in items)


def view(p, full=True):
    terms, items = current(p)
    result = {
        k: p[k]
        for k in (
            "id",
            "reference",
            "kind",
            "community",
            "status",
            "version",
            "revision",
            "response_due",
            "resolution_due",
            "first_response",
        )
    }
    result.update(
        community_key=profile("community",p["community_id"])["public_id"],
        guests=terms["guests"],
        date=items[0]["date"],
        overdue=p["status"] not in (*CLOSED, "awaiting_allocation")
        and now() > (p["resolution_due"] if p["first_response"] else p["response_due"]),
    )
    quote = one(
        """SELECT total FROM request_quotes WHERE part_id=? AND revision=?
              AND result IN ('open','accepted') ORDER BY version DESC LIMIT 1""",
        p["id"],
        p["revision"],
    )
    result["total"] = quote["total"] if quote else amount(items)
    status=one("SELECT state,confirmed_at FROM booking_workflows WHERE part_id=?",p["id"])
    if status and status["state"]!="revised":
        result["workflow"]=status["state"]
        result["confirmed_at"]=status["confirmed_at"]
    if full and p["status"] == "awaiting_allocation":
        summary = one(
            """SELECT a.state, min(r.expires_at) until FROM allocations a
               JOIN reservations r ON r.allocation_id=a.id
               WHERE a.part_id=? AND r.state='held' AND r.expires_at>?
               GROUP BY a.id""", p["id"], now()
        )
        if summary:
            result["hold_until"] = summary["until"]
            result["partial_hold"] = summary["state"] != "held"
    if full:
        result.update(
            terms=terms,
            items=items,
            quotes=quotes(p),
            comments=comments(p),
            **history(p),
        )
    return result


def parent(r, full=True):
    result = {
        k: r[k]
        for k in (
            "id",
            "kind",
            "reference",
            "budget",
            "version",
            "updated_at",
            "closed_at",
        )
    }
    parts = [
        view(p, full) for p in rows(PART + " WHERE r.id=? ORDER BY p.rowid", r["id"])
    ]
    active = [p for p in parts if p["status"] not in CLOSED]
    total = (
        sum(p["total"] for p in active)
        if all(p["total"] is not None for p in active)
        else None
    )
    if full:
        result.update(json.loads(r["private_data"]))
    return dict(
        result,
        parts=parts,
        total=total,
        reviewed=sum(bool(p["first_response"]) for p in parts),
    )


def prepare():
    data = g.data.get("draft")
    if not isinstance(data, dict):
        abort(400)
    kind = valid.member(data.get("kind"), ("saved", "group"))
    budget, trip, excluded, parts = (valid.group if kind == "group" else valid.saved)(
        data
    )
    review = {
        "draft": data,
        "budget": budget,
        "excluded": excluded,
        "parts": parts,
        "total": amount([x for p in parts for x in p["items"]]),
    }
    return review | {"review": fingerprint(review)}, trip


def write_revision(p, value):
    rid = uid()
    execute(
        "INSERT INTO request_revisions VALUES(?,?,?,?,?)",
        rid,
        p["id"],
        p["revision"],
        json.dumps(value["terms"]),
        now(),
    )
    for index, x in enumerate(value["items"]):
        listing = gate(x["listing"])["id"] if "listing" in x else None
        execute(
            "INSERT INTO request_items VALUES(?,?,?,?,?,?,?)",
            rid,
            index,
            listing,
            x["quantity"],
            x["unit"],
            x["price"],
            json.dumps(x),
        )


def check_version(row):
    if number(g.data.get("version"), 1) != row["version"]:
        abort(409)


def receipt(r):
    return {"request_id": r["id"], "reference": r["reference"]}


def submit(previous=None):
    fields("draft", "ack", "review", "version")
    data, trip = prepare()
    if g.data.get("ack") is not True or g.data.get("review") != data["review"]:
        abort(409)
    draft = data["draft"]
    private = json.dumps({"draft": draft, "excluded": data["excluded"], "acknowledged_review":data["review"]})
    parts = {gate(p["community_key"])["community_id"]: p for p in data["parts"]}
    if not all(p["ready"] for p in parts.values()):
        abort(409)
    if previous:
        check_version(previous)
        old = rows(PART + " WHERE r.id=?", previous["id"])
        active = {p["community_id"]: p for p in old if p["status"] not in CLOSED}
        if (
            active.keys() != parts.keys()
            or previous["kind"] != draft["kind"]
            or previous["itinerary_id"] != trip
            or not active
        ):
            abort(409)
        execute(
            """UPDATE booking_requests SET private_data=?,budget=?,updated_at=?,version=version+1 WHERE id=?""",
            private,
            data["budget"],
            now(),
            previous["id"],
        )
        for cid, p in active.items():
            value = parts[cid]
            if previous["budget"]==data["budget"] and current(p) == (value["terms"], value["items"]):
                continue
            from .workflow_validation import check_edit
            check_edit(p["id"],"amend")
            invalidate(p, "superseded")
            from .reservations import release_part
            release_part(p["id"],"amended")
            p["revision"] += 1
            write_revision(p, value)
            execute(
                """UPDATE request_parts SET status='under_review',version=version+1,revision=?,
                first_response=NULL,response_due=?,resolution_due=? WHERE id=?""",
                p["revision"],
                now() + 86400,
                now() + 172800,
                p["id"],
            )
            record(p, "amended", "traveller")
        return receipt(previous)
    key = uid()
    ref = "SY-" + "".join(
        secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(8)
    )
    execute(
        """INSERT INTO booking_requests(id,reference,owner_id,kind,itinerary_id,private_data,budget,created_at,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?)""",
        key,
        ref,
        g.user["id"],
        draft["kind"],
        trip,
        private,
        data["budget"],
        now(),
        now(),
    )
    for cid, value in parts.items():
        pid = uid()
        execute(
            """INSERT INTO request_parts(id,request_id,community_id,community,status,response_due,resolution_due)
            VALUES(?,?,?,?,'submitted',?,?)""",
            pid,
            key,
            cid,
            value["community"],
            now() + 86400,
            now() + 172800,
        )
        p = part(pid)
        write_revision(p, value)
        record(p, "submitted", "traveller")
    return {"request_id": key, "reference": ref}


def invalidate(p, state):
    execute(
        """UPDATE request_quotes SET result=?,decided_at=? WHERE part_id=? AND result='open'""",
        state,
        now(),
        p["id"],
    )


def transition(p, status, event=None, note=""):
    first = p["first_response"] or (now() if p["role"] == "coordinator" else None)
    execute(
        "UPDATE request_parts SET status=?,version=version+1,first_response=? WHERE id=?",
        status,
        first,
        p["id"],
    )
    active = one(
        """SELECT 1 FROM request_parts p LEFT JOIN booking_workflows w ON w.part_id=p.id
           WHERE p.request_id=? AND p.status NOT IN ('declined','cancelled')
           AND coalesce(w.state,'') NOT IN ('completed','cancelled','no_show')""",
        p["request_id"],
    )
    execute(
        "UPDATE booking_requests SET updated_at=?,version=version+1,closed_at=? WHERE id=?",
        now(),
        None if active else now(),
        p["request_id"],
    )
    record(p, event or status, p["role"], note)
    return {"_parent": p["request_id"], "status": status, "part_id":p["id"]}
