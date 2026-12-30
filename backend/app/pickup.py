"""The short code is derived on demand. Only a digest and opaque ID persist."""

import hmac

from flask import abort, current_app, g

from .db import execute, one, uid
from .fulfilment import finish, outcome
from .publication import number
from .security import now
from .workflow_history import event
from .workflow_validation import LIVE, current, receipt, version


def mac(key):
    return hmac.digest(current_app.extensions["pickup_secret"], key.encode(), "sha256")


def code(key):
    return str(int.from_bytes(mac("code:" + key)[:8], "big") % 100000000).zfill(8)


def ready(w):
    if w["state"] not in LIVE or not w["confirmed_at"]:
        abort(409)
    return [
        i
        for i in current(w)
        if i["state"] == "ready"
        and i["category"] == "product"
        and i["start_at"] <= now() < i["end_at"]
    ]


def issue(w):
    version(w)
    items = ready(w)
    if not items:
        abort(409)
    key = uid()
    until = min(now() + 600, min(i["end_at"] for i in items))
    execute(
        "UPDATE pickup_tokens SET used=? WHERE part_id=? AND used IS NULL",
        now(),
        w["part_id"],
    )
    execute(
        "INSERT INTO pickup_tokens VALUES(?,?,?,?,?,0,NULL)",
        key,
        w["part_id"],
        w["version"],
        mac(key + code(key)).hex(),
        until,
    )
    return receipt(w) | {"token": key, "expires": until}


def reveal(result):
    row = one("SELECT * FROM pickup_tokens WHERE id=?", result["token"])
    if not row or row["used"] or row["expires"] <= now() or row["attempts"] >= 5:
        abort(409)
    return {"code": code(row["id"]), "expires": row["expires"]}


def verify(w):
    version(w, "code", "lines")
    items = {i["id"]: i for i in ready(w)}
    token = one(
        "SELECT * FROM pickup_tokens WHERE part_id=? AND used IS NULL", w["part_id"]
    )
    if (
        not token
        or token["expires"] <= now()
        or token["version"] != w["version"]
        or token["attempts"] >= 5
    ):
        abort(409)
    supplied = g.data.get("code")
    if (
        not isinstance(supplied, str)
        or len(supplied) != 8
        or not supplied.isascii()
        or not supplied.isdigit()
    ):
        abort(400)
    if not hmac.compare_digest(token["digest"], mac(token["id"] + supplied).hex()):
        execute("UPDATE pickup_tokens SET attempts=attempts+1 WHERE id=?", token["id"])
        return receipt(w) | {"ok": False, "invalid": True}
    lines = g.data.get("lines")
    if not isinstance(lines, dict) or not lines or lines.keys() - items.keys():
        abort(400)
    for key, value in lines.items():
        i = items[key]
        amount = number(value, 1, i["actual"])
        if i["owner_user_id"] == g.user["id"]:
            abort(403)
        if not execute(
            "UPDATE inventory SET quantity=quantity-? WHERE listing_id=? AND quantity>=?",
            amount,
            i["listing_id"],
            amount,
        ).rowcount:
            abort(409)
        execute("INSERT INTO pickup_lines VALUES(?,?,?)", token["id"], key, amount)
        execute(
            "INSERT INTO inventory_movements VALUES(?,?,?,?)",
            key,
            amount,
            g.user["id"],
            now(),
        )
        finish(i, amount)
    execute("UPDATE pickup_tokens SET used=? WHERE id=?", now(), token["id"])
    event(w, "picked_up", outcome(w))
    return receipt(w)
