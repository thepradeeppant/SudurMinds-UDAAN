from flask import abort, g

from ..financial_corrections import queue
from ..financial_disputes import dispute
from ..financial_operations import once
from ..financial_permissions import financial_access, local, require
from ..reconciliation import items
from ..security import private
from . import api


@api.get("/financial-reviews")
@private
def reviews_finance():
    return queue()


@api.post("/financial-reviews/<key>")
@private
def review_finance(key):
    data = items("i.id=?", key)
    if not data:
        abort(404)
    x = data[0]
    require(
        local(x)
        or financial_access(x)
        or x["organizer"] == g.user["id"]
        or (g.user["is_admin"] and g.data.get("issue"))
    )
    return once(lambda: dispute(x))
