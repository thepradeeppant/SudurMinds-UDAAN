"""Proposals never update the public catalogue, stock, allocations or sales."""

import json

from flask import abort, g

from . import bookings as b
from . import request_validation as v
from .db import execute, one, uid
from .notifications import record
from .pricing import cost
from .publication import clean, number
from .request_workflow import check_budget
from .security import now
from .validation import fields


def find(key, role):
    quote = one("SELECT * FROM request_quotes WHERE id=?", key)
    if not quote:
        abort(404)
    return b.part(quote["part_id"], role), quote


def live(p, q):
    if (
        p["status"] != "quoted"
        or q["revision"] != p["revision"]
        or q["result"] != "open"
        or q["expires_at"] <= now()
    ):
        abort(409)


def price(x, change, terms):
    v.allowed(change, "price", "quantity", "substitution", "description", "start")
    qty = number(change.get("quantity"), 0, x["quantity"])
    if qty < x["quantity"] and not terms["partial"]:
        abort(400)
    unit_price = number(change.get("price"))
    sub = v.member(change.get("substitution", ""), ["", *terms["alternatives"]])
    description = clean(change.get("description", ""), 200, bool(sub))
    if description and not sub:
        abort(400)
    if sub == "similar" and (x["price"] is None or unit_price > x["price"]):
        abort(400)
    start = x["start"]
    if sub == "time":
        start = number(change.get("start"), start, x["end"] - 1)
        if "duration" in x and start+x["duration"]>x["end"]:
            abort(400)
    elif "start" in change and change["start"]!=start:
        abort(400)
    line = dict(
        x,
        quantity=qty,
        price=unit_price,
        substitution=sub,
        description=description,
        start=start,
    )
    return line | {"cost": cost(line, qty) if qty else 0}


def issue(p, previous=None):
    fields(
        "version",
        "items",
        "fees",
        "reason",
        "includes",
        "excludes",
        "pickup",
        "pickup_start",
        "pickup_end",
    )
    b.check_version(p)
    if previous:
        live(p, previous)
    elif p["status"] not in ("under_review", "awaiting_quote"):
        abort(409)
    terms, items = b.current(p)
    cutoff = v.revalidate(p, terms, items)
    changes = g.data.get("items")
    fees = g.data.get("fees", [])
    if (
        not isinstance(changes, list)
        or len(items) != len(changes)
        or not isinstance(fees, list)
        or len(fees) > 10
    ):
        abort(400)
    lines = [price(x, y, terms) for x, y in zip(items, changes, strict=True)]
    if not any(x["quantity"] for x in lines):
        abort(400)
    extra = []
    for f in fees:
        v.allowed(f, "label", "amount")
        extra.append(
            {
                "label": clean(f.get("label"), 80, True),
                "amount": number(f.get("amount")),
            }
        )
    total = sum(x["cost"] for x in lines) + sum(f["amount"] for f in extra)
    if total>2**53-1:
        abort(400)
    proposed = {
        k: clean(g.data.get(k, ""), 400, k == "reason")
        for k in ("reason", "includes", "excludes")
    }
    proposed["fees"] = extra
    if "pickup" in terms:
        point = clean(g.data.get("pickup", terms["pickup"]), 80, True)
        start, end = v.window(terms | g.data, "pickup_")
        if (
            (point, start, end)
            != (
                terms["pickup"],
                terms["pickup_start"],
                terms["pickup_end"],
            )
            and "revised" not in terms["alternatives"]
            and not (
                "time" in terms["alternatives"]
                and point == terms["pickup"]
                and terms["pickup_start"] <= start < end <= terms["pickup_end"]
            )
        ):
            abort(400)
        place = v.points(p["community_id"]).get(point)
        if not place or not terms["start"] <= start < end <= terms["end"]:
            abort(409)
        proposed.update(pickup=point, place=place, pickup_start=start, pickup_end=end)
    elif any(k.startswith("pickup") for k in g.data):
        abort(400)
    version = one(
        "SELECT coalesce(max(version),0)+1 n FROM request_quotes WHERE part_id=?",
        p["id"],
    )["n"]
    b.invalidate(p, "superseded")
    key = uid()
    created=now()
    execute(
        """INSERT INTO request_quotes VALUES(?,?,?,?,?,?,?,?,?,'open',NULL)""",
        key,
        p["id"],
        p["revision"],
        version,
        g.user["id"],
        json.dumps(proposed),
        total,
        created,
        min(created + 86400, cutoff),
    )
    for i, line in enumerate(lines):
        execute(
            "INSERT INTO quote_items VALUES(?,?,?,?,?)",
            key,
            i,
            line["quantity"],
            line["price"],
            json.dumps(line),
        )
    return b.transition(p, "quoted", "revised" if previous else "quoted") | {
        "quote": key
    }


def decide(p, q, action):
    fields("version", "ack", "reason", "budget")
    b.check_version(p)
    live(p, q)
    if action == "accept":
        if g.data.get("ack") is not True:
            abort(400)
        terms, items = b.current(p)
        proposal = json.loads(q["terms"])
        v.revalidate(p, terms | proposal, items)
        if "budget" in g.data:
            budget = number(g.data["budget"], q["total"], 500000000000)
            old = one("SELECT budget FROM booking_requests WHERE id=?", p["request_id"])
            if budget <= old["budget"]:
                abort(400)
            execute(
                "UPDATE booking_requests SET budget=? WHERE id=?",
                budget,
                p["request_id"],
            )
            record(p, "budget_updated", "traveller")
        check_budget(p, q["total"])
        execute(
            "UPDATE request_quotes SET result='accepted',decided_at=? WHERE id=?",
            now(),
            q["id"],
        )
        record(p, "accepted", "traveller")
        return b.transition(p, "awaiting_allocation")
    b.invalidate(p, "rejected")
    reason = clean(g.data.get("reason", ""), 400, action == "request-revision")
    return b.transition(
        p,
        "revision_requested" if action == "request-revision" else "awaiting_quote",
        "revision_requested" if action == "request-revision" else "rejected",
        reason,
    )
