from flask import abort, g

from .db import one
from .finance import post
from .financial_validation import positive
from .payment_distribution import distribute
from .validation import fields, text


def remaining(e, x, exclude=""):
    base = one(
        "SELECT amount FROM financial_allocations WHERE entry=? AND earning=?",
        e["id"],
        x["id"],
    )["amount"]
    used = one(
        """SELECT coalesce(sum(a.amount),0) n FROM financial_entries r JOIN financial_allocations a ON r.id=a.entry
        LEFT JOIN financial_verifications v ON v.entry=r.id WHERE r.parent=? AND a.earning=? AND r.id<>? AND coalesce(v.approved,1)=1
        AND NOT EXISTS(SELECT 1 FROM financial_entries b JOIN financial_verifications s ON s.entry=b.id WHERE b.parent=r.id AND s.approved=1)""",
        e["id"],
        x["id"],
        exclude,
    )["n"]
    return base - used


def adjust(e, shares, reverse):
    fields("reference", "amount", "reason", "earning")
    if not one(
        "SELECT 1 FROM financial_verifications WHERE entry=? AND approved=1", e["id"]
    ):
        abort(409)
    available = {x["id"]: remaining(e, x) for x in shares}
    if reverse:
        if e["kind"] == "reverse" or sum(available.values()) != e["amount"]:
            abort(409)
        split = available
    else:
        if e["kind"] != "payment":
            abort(409)
        if g.data.get("earning"):
            k = text("earning")
            if k not in available:
                abort(400)
            available = {k: available[k]}
        split = distribute(positive(), available)
    return post(
        shares,
        "reverse" if reverse else "refund",
        e["method"],
        split,
        parent=e["id"],
        reason=text("reason", 200),
    )
