from flask import abort, current_app, g

from .db import execute, one, rows, uid
from .financial_history import record
from .financial_validation import reference
from .reconciliation import items
from .security import now


def entry(key):
    row = one("SELECT * FROM financial_entries WHERE id=?", key)
    if not row:
        abort(404)
    shares = items(
        "i.id IN (SELECT earning FROM financial_allocations WHERE entry=?)", key
    )
    if not shares:
        abort(404)
    return row, shares


def post(shares, kind, method, split, authority=None, parent=None, reason=""):
    if not current_app.config["PAYMENT_RECORDING_ENABLED"]:
        abort(403)
    x = shares[0]
    if any(i["blocked"] or i["part"] != x["part"] for i in shares):
        abort(409)
    ref, unique = reference(
        method, kind, x["community"] if method != "cash" else x["part"]
    )
    key = uid()
    execute(
        "INSERT INTO financial_entries VALUES(?,?,?,?,?,?,?,?,?,?)",
        key,
        x["part"],
        kind,
        parent,
        g.user["id"],
        method,
        sum(split.values()),
        now(),
        authority,
        unique,
    )
    for item, value in split.items():
        execute("INSERT INTO financial_allocations VALUES(?,?,?)", key, item, value)
    execute("INSERT INTO financial_evidence VALUES(?,?,?)", key, ref, reason)
    if parent:
        execute("INSERT INTO financial_corrections VALUES(?,?,?)", key, reason, parent)
    record([i for i in shares if i["id"] in split], kind, key)
    return {"id": key}


def cleanup_finance():
    from .provenance import origin

    if origin() != "fictional":
        return
    cutoff = one(
        "SELECT unixepoch(?,'unixepoch',?) t",
        now(),
        f"-{current_app.config['FINANCIAL_RETENTION_MONTHS']} months",
    )["t"]
    for row in rows("SELECT DISTINCT part FROM earning_items"):
        part = row["part"]
        shares = items("i.part=?", part)
        if not shares or any(
            x["blocked"]
            or x["at"] >= cutoff
            or x["unsettled"]
            or x["outstanding"]
            or any(
                e["verified"] is None or e["verified"] >= cutoff for e in x["events"]
            )
            for x in shares
        ):
            continue
        if one(
            "SELECT 1 FROM financial_disputes WHERE earning IN (SELECT id FROM earning_items WHERE part=?) AND (resolved IS NULL OR resolved>=?)",
            part,
            cutoff,
        ):
            continue
        execute("DELETE FROM financial_events WHERE part=?", part)
        execute("DELETE FROM financial_entries WHERE part=?", part)
        execute("DELETE FROM earning_items WHERE part=?", part)
    execute("DELETE FROM financial_operations WHERE at<?", cutoff)
    execute(
        "DELETE FROM data_provenance WHERE origin='fictional' AND source IN ('fulfilled','demo') AND id NOT IN (SELECT provenance FROM earning_items)"
    )
