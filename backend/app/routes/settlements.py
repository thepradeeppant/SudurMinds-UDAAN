from flask import abort

from ..financial_operations import once
from ..financial_permissions import collector, financial_access, require
from ..reconciliation import items
from ..security import private
from ..settlements import settle
from ..validation import text
from . import api


@api.post("/settlements")
@private
def settlement():
    shares = items("i.part=?", text("part"))
    key = text("earning")
    x = next((i for i in shares if i["id"] == key), None)
    if not x:
        abort(404)
    require(collector(shares) and (x["owner_user_id"] or financial_access(x)))
    return once(lambda: settle(shares, x))
