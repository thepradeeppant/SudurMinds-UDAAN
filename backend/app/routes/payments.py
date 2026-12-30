from flask import abort, g

from .. import payment_verification, payments, refunds
from ..finance import entry
from ..financial_operations import once
from ..financial_permissions import local, require
from ..reconciliation import items
from ..security import private
from ..validation import text
from . import api


@api.post("/payments")
@private
def payment():
    shares = items("i.part=?", text("part"))
    auth = payments.authorize(shares)
    return once(lambda: payments.submit(shares, auth))


@api.post("/payments/<key>/<op>")
@api.post("/settlements/<key>/<op>")
@private
def payment_action(key, op):
    e, shares = entry(key)
    if op in ("verify", "acknowledge"):
        require(payment_verification.allowed(e, shares))
        return once(lambda: payment_verification.verify(e, shares))
    if op not in ("refunds", "reverse"):
        abort(404)
    require(
        local(shares[0]) and all(i["owner_user_id"] != g.user["id"] for i in shares)
    )
    return once(lambda: refunds.adjust(e, shares, op == "reverse"))
