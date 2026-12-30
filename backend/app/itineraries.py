"""Owner-only saved itineraries. No copied listing descriptions or private locations."""

import json
from datetime import datetime, timedelta

from flask import abort, g

from .availability import KTM
from .db import execute, one, rows, uid
from .planner import Planner, items
from .publication import clean, number
from .security import digest, now


def owned(key):
    row = one(
        "SELECT * FROM itineraries WHERE public_id=? AND owner_id=? AND expires_at>?",
        key,
        g.user["id"],
        now(),
    )
    if not row:
        abort(404)
    return row


def snapshot(plan):
    return {
        "total": plan["summary"]["total"],
        "local": plan["summary"]["local"],
        "extra": plan["extra"],
        "drive": plan["drive"],
        "issues": plan["issues"],
        "lines": [
            {
                k: x[k]
                for k in (
                    "id",
                    "version",
                    "price",
                    "cost",
                    "beneficiary",
                    "day",
                    "start",
                    "quantity",
                    "locked",
                )
            }
            for x in plan["items"]
        ],
    }


def revision(plan):
    return digest(json.dumps(snapshot(plan), sort_keys=True))


def metadata(row):
    p = json.loads(row["preferences"])
    saved = json.loads(row["snapshot"])
    return {
        "public_id": row["public_id"],
        "name": row["name"],
        "start_day": row["start_day"],
        "end_day": row["end_day"],
        "version": row["version"],
        "updated_at": row["updated_at"],
        "travellers": p["travellers"],
        "mode": p["mode"],
        "budget": p["budget_paisa"]
        * (p["travellers"] if p["budget_basis"] == "person" else 1),
        "total": saved["total"],
    }


def read(row):
    expenses = {
        r["kind"]: r["amount"]
        for r in rows(
            "SELECT kind,amount FROM itinerary_expenses WHERE itinerary_id=?", row["id"]
        )
    }
    planner = Planner(json.loads(row["preferences"]), expenses)
    entries = rows(
        """SELECT x.public_id id,i.day,i.start_min start,i.quantity,i.locked
        FROM itinerary_items i JOIN publication_permissions x ON x.id=i.listing_id
        WHERE i.itinerary_id=? ORDER BY i.position""",
        row["id"],
    )
    for entry in entries:
        entry["locked"] = bool(entry["locked"])
    plan = planner.evaluate(entries)
    before = json.loads(row["snapshot"])
    plan["estimate"] = revision(
        planner.evaluate([x for x in entries if x["id"] in planner.offers])
    )
    changed = before != snapshot(plan)
    # Retain the historic total, but suppress individual records that are no longer public.
    before["lines"] = [x for x in before["lines"] if x["id"] in planner.offers]
    return (
        planner.response()
        | metadata(row)
        | {
            "plan": plan,
            "previous": before,
            "changed": changed,
            "review": revision(plan),
            "missing_count": len(entries) - len(plan["items"]),
        }
    )


def check(row):
    if number(g.data.get("version"), 1) != row["version"]:
        abort(409)


def save(row=None, ack=False):
    if row:
        check(row)
        current = read(row)
        if current["changed"] and (
            not ack or g.data.get("review") != current["review"]
        ):
            abort(409)
    elif (
        one(
            "SELECT count(*) n FROM itineraries WHERE owner_id=? AND expires_at>?",
            g.user["id"],
            now(),
        )["n"]
        >= 10
    ):
        abort(409)
    p = Planner(g.data.get("preferences"), g.data.get("expenses", {}))
    entries = items(g.data.get("items"), p.p["days"])
    plan = p.evaluate(entries)
    if "past" in plan["issues"] or "unavailable" in plan["issues"]:
        abort(409)
    if g.data.get("estimate") != revision(plan):
        abort(409)
    name = clean(g.data.get("name"), 80, True)
    expiry = int(
        datetime.combine(
            p.end + timedelta(days=91), datetime.min.time(), KTM
        ).timestamp()
    )
    values = (
        name,
        json.dumps(p.p),
        p.departure.date().isoformat(),
        p.end.isoformat(),
        json.dumps(snapshot(plan)),
        now(),
        expiry,
    )
    if row:
        key = row["public_id"]
        i = row["id"]
        execute(
            """UPDATE itineraries SET name=?,preferences=?,start_day=?,end_day=?,snapshot=?,
          updated_at=?,expires_at=?,version=version+1 WHERE id=?""",
            *values,
            i,
        )
        execute("DELETE FROM itinerary_items WHERE itinerary_id=?", i)
        execute("DELETE FROM itinerary_expenses WHERE itinerary_id=?", i)
    else:
        key = uid()
        i = execute(
            """INSERT INTO itineraries(name,preferences,start_day,end_day,snapshot,updated_at,
            expires_at,created_at,owner_id,public_id) VALUES(?,?,?,?,?,?,?,?,?,?)""",
            *values,
            now(),
            g.user["id"],
            key,
        ).lastrowid
    for index, x in enumerate(entries):
        execute(
            "INSERT INTO itinerary_items VALUES(?,?,?,?,?,?,?)",
            i,
            index,
            p.offers[x["id"]]["_listing"],
            x["day"],
            x["start"],
            x["quantity"],
            x["locked"],
        )
    for k, v in p.expenses.items():
        execute("INSERT INTO itinerary_expenses VALUES(?,?,?)", i, k, v)
    return metadata(owned(key))
