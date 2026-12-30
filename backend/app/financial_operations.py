import json

from flask import abort, g, request

from .db import execute, one
from .idempotency import fingerprint
from .security import now
from .validation import text


def once(action):
    actor = g.user["id"]
    key = text("key", 100)
    if len(key) < 16:
        abort(400)
    g.data.pop("key")
    digest = fingerprint([request.path, g.data])
    saved = one(
        "SELECT * FROM financial_operations WHERE actor=? AND key=?", actor, key
    )
    if saved:
        if saved["digest"] != digest:
            abort(409)
        return json.loads(saved["response"])
    result = action()
    execute(
        "INSERT INTO financial_operations VALUES(?,?,?,?,?)",
        actor,
        key,
        digest,
        json.dumps(result),
        now(),
    )
    return result
