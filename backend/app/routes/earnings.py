from flask import abort, g

from .. import bookings
from ..allocation_matching import demand
from ..db import one
from ..earnings import view
from ..financial_permissions import financial_access
from ..reconciliation import items
from ..security import private
from ..workflow_validation import get
from . import api


@api.get("/earnings/me")
@private
def own_receipts():
    data = [x for x in items() if financial_access(x)]
    if not data and not one(
        "SELECT 1 FROM memberships WHERE user_id=? AND role='provider' AND status='active'",
        g.user["id"],
    ):
        abort(403)
    return view(data, "provider")


@api.get("/trips/<key>/payments")
@private
def travel_receipts(key):
    data = items("i.part=? AND i.organizer=?", key, g.user["id"])
    result = view(data, "traveller")
    part = one(bookings.PART + " WHERE p.id=?", key)
    if not part and data:
        return result
    w = get(key, "traveller")
    if w["status"] == "awaiting_allocation":
        terms, _lines, total = demand(part)
        result.update(
            quoted=total,
            confirmed=total if w["confirmed_at"] else 0,
            fees=sum(f["amount"] for f in terms.get("fees", [])),
        )
    return result


@api.get("/payments")
@private
def traveller_finances():
    return view(items("i.organizer=?", g.user["id"]), "traveller")
