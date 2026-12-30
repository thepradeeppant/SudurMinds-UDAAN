"""Only the agreed request revision and its accepted quote can supply demand."""

import json

from flask import abort, g

from . import bookings as b
from .allocation_validation import get
from .db import execute, one
from .publication import gate, number
from .specifications import compatible


def demand(p):
    terms, items = b.current(p)
    quote = next(
        (
            q
            for q in b.quotes(p)
            if q["revision"] == p["revision"] and q["result"] == "accepted"
        ),
        None,
    )
    if p["status"] != "awaiting_allocation" or (p["kind"] == "group" and not quote):
        abort(409)
    if quote:
        terms = terms | quote["terms"]
        items = quote["items"]
    lines = []
    for pos, x in enumerate(items):
        if not x["quantity"]:
            continue
        spec = one(
            "SELECT specification FROM request_item_matches WHERE part_id=? AND revision=? AND position=?",
            p["id"],
            p["revision"],
            pos,
        )
        if not spec and x.get("listing"):
            spec = one(
                "SELECT specification FROM listing_specifications WHERE listing_id=?",
                gate(x["listing"])["id"],
            )
        lines.append(
            x | {"position": pos, "specification": spec and spec["specification"]}
        )
    return terms, lines, quote["total"] if quote else b.amount(items)


def match(p):
    terms, items, _ = demand(p)
    index = number(g.data.get("position"))
    x = next((x for x in items if x["position"] == index), None)
    if not x or g.data.get("checked") is not True:
        abort(400)
    s = get("offering_specifications", g.data.get("specification"))
    compatible(s, p["community_id"], x)
    if (
        x.get("listing")
        and x.get("substitution") not in ("provider", "similar", "revised")
        and x["specification"] != s["id"]
    ):
        abort(409)
    attrs = json.loads(s["attributes"])
    if (
        x["category"] == "product"
        and terms.get("pickup")
        and attrs.get("pickup") != terms["pickup"]
    ):
        abort(409)
    execute(
        "INSERT OR REPLACE INTO request_item_matches VALUES(?,?,?,?,?,unixepoch())",
        p["id"],
        p["revision"],
        index,
        s["id"],
        g.user["id"],
    )
    return s["name"]
