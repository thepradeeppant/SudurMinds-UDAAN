from flask import abort, g

from .finance import post
from .financial_permissions import collector, financial_access, require
from .financial_validation import fresh, positive
from .payment_distribution import distribute
from .payment_simulation import check
from .validation import choice, fields, text


def authorize(shares):
    if not shares:
        abort(404)
    x = shares[0]
    if x["kind"] == "group":
        require(collector(shares))
        return "coordinator"
    key = text("earning")
    item = next((i for i in shares if i["id"] == key), None)
    if not item:
        abort(404)
    auth = financial_access(item)
    require(auth)
    return auth


def submit(shares, auth):
    fields("part", "amount", "channel", "reference", "earning", "version")
    fresh(shares)
    method = choice("channel", ("cash", "wallet", "bank", "simulated"))
    check(method)
    group = shares[0]["kind"] == "group"
    split = distribute(
        positive(),
        {
            x["id"]: x["outstanding"] - x["pending"]
            for x in shares
            if not x["blocked"] and (group or x["id"] == g.data.get("earning"))
        },
    )
    return post([x for x in shares if x["id"] in split], "payment", method, split, auth)
