from flask import abort

from .finance import post
from .financial_validation import fresh, positive
from .payment_simulation import check
from .validation import choice, fields


def settle(shares, item):
    fields("part", "earning", "version", "reference", "channel", "amount")
    fresh(shares)
    method = choice("channel", ("cash", "bank", "wallet", "simulated"))
    check(method)
    amount = positive()
    if item["kind"] != "group" or amount > item["unsettled"] - item["held"]:
        abort(409)
    return post([item], "settlement", method, {item["id"]: amount}, "coordinator")
