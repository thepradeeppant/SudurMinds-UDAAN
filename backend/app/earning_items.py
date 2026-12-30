"""Freeze the agreed assignment at receipt, before operational cleanup."""

from . import bookings
from .allocation_matching import demand
from .db import execute, one, uid
from .pricing import cost
from .provenance import source
from .security import now
from .workflow_validation import find


def snapshot(i, actual):
    w = find(i["part_id"])
    p = one(bookings.PART + " WHERE p.id=?", w["part_id"])
    terms, lines, _ = demand(p)
    line = next(x for x in lines if x["position"] == i["position"])
    provider = one(
        """SELECT p.id,h.id household FROM providers p LEFT JOIN households h
        ON h.id=p.household_id AND h.status='active' WHERE p.id=?""",
        i["provider_id"],
    )
    partial = actual != i["quantity"]
    divisible = i["category"] in ("product", "meal") and i["unit"] not in (
        "group",
        "session",
    )
    value = (
        i["amount"]
        if not partial
        else min(cost(line, actual), i["amount"])
        if divisible
        else 0
    )
    execute(
        """INSERT INTO earning_items VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        uid(),
        i["id"],
        i["assignment_id"],
        w["part_id"],
        w["reference"],
        w["community_id"],
        provider["id"],
        provider["household"],
        w["owner_id"],
        w["kind"],
        terms["guests"],
        i["category"],
        i["title"],
        i["unit"],
        actual,
        i["amount"],
        i["amount"],
        value,
        i["start_at"],
        now(),
        source("fulfilled"),
        int(partial),
        one(
            """SELECT v.actor FROM coordinator_verifications v JOIN booking_consents b
            ON b.verification=v.id WHERE v.part_id=? ORDER BY v.version DESC LIMIT 1""",
            w["part_id"],
        )["actor"],
    )
