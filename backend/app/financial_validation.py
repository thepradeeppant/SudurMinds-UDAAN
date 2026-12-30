from flask import abort, g

from .idempotency import fingerprint
from .publication import number
from .security import digest
from .validation import text


def positive():
    return number(g.data.get("amount"), 1, 2**53 - 1)


def reference(method, kind, scope):
    ref = text("reference", 80)
    return ref, digest("|".join((method, kind, str(scope), ref.casefold())))


def version(items):
    return fingerprint([(x["id"], x["changes"], x["blocked"]) for x in items])


def fresh(items):
    if g.data.get("version") != version(items):
        abort(409)
