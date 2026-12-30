"""Replay only safe receipts, inside the API's authenticated write transaction."""

import json

from flask import abort, g, request

from .db import execute, one
from .publication import clean
from .security import digest, now


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":")))


def once(action):
    # Resource-specific callers authorize the actor before checking receipts.
    key = clean(g.data.pop("key", None), 100, True)
    if len(key) < 16:
        abort(400)
    user = g.user["id"]
    payload = fingerprint([request.path, g.data])
    existing = one(
        "SELECT * FROM request_operations WHERE actor_id=? AND operation_key=?",
        user,
        key,
    )
    if existing:
        if existing["payload_hash"] != payload:
            abort(409)
        return json.loads(existing["response"])
    receipt = action()
    parent_id = receipt.pop("_parent", None) or receipt.get("request_id")
    execute(
        "INSERT INTO request_operations VALUES(?,?,?,?,?,?)",
        user,
        key,
        payload,
        parent_id,
        json.dumps(receipt),
        now(),
    )
    return receipt
