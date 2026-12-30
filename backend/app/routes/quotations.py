from flask import request

from .. import bookings as b
from .. import quotations as q
from ..idempotency import once
from ..security import private
from . import api


@api.post("/coordinator/requests/<key>/quotes")
@private
def create_quote(key):
    p = b.part(key, "coordinator")
    return once(lambda: q.issue(p))


@api.post("/coordinator/quotes/<key>/revise")
@private
def revise_quote(key):
    p, quote = q.find(key, "coordinator")
    return once(lambda: q.issue(p, quote))


@api.get("/request-parts/<key>/quotes")
@private
def list_quotes(key):
    return {"quotes": b.quotes(b.part(key))}


@api.post("/quotes/<key>/accept")
@api.post("/quotes/<key>/reject")
@api.post("/quotes/<key>/request-revision")
@private
def quote_response(key):
    p, quote = q.find(key, "traveller")
    return once(lambda: q.decide(p, quote, request.path.rsplit("/", 1)[1]))
