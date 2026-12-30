"""All reservation mutations run in the caller's immediate transaction."""

from flask import abort

from . import publication as pub
from .allocation_history import change
from .allocation_validation import active_clause
from .db import execute, one, rows, uid
from .participation import authorize, eligible
from .permissions import delegated, owner
from .request_validation import points
from .rotation import advance
from .security import now

JOIN = """SELECT r.*,a.position,a.quantity,a.subtotal,a.provider_id,a.community_id,a.specification,
       x.public_id listing,p.public_id provider,p.display_name name,s.name spec,
       v.request_revision,v.snapshot FROM reservations r
       JOIN allocation_assignments a ON a.id=r.assignment_id
       JOIN allocation_revisions v ON v.id=a.revision_id
       JOIN publication_permissions x ON x.id=a.listing_id
       JOIN providers p ON p.id=a.provider_id JOIN offering_specifications s ON s.id=a.specification """


def active(allocation=None, listing=None):
    where = ["1=1"]
    args = []
    for name, value in (("allocation_id", allocation), ("listing_id", listing)):
        if value is not None:
            where.append("r." + name + "=?")
            args.append(value)
    return rows(
        JOIN
        + " WHERE "
        + active_clause()
        + " AND "
        + " AND ".join(where)
        + " ORDER BY r.rowid",
        *args,
    )


def stock(listing):
    return one(
        "SELECT coalesce(sum(units),0) n FROM reservations r WHERE listing_id=? AND resource_id IS NULL AND "
        + active_clause(),
        listing,
    )["n"]


def load(resource, start, end, planned=()):
    records = rows(
        "SELECT units,exclusive,start_at,end_at FROM reservations r WHERE resource_id=? AND start_at<? AND end_at>? AND ("
        + active_clause()
        + " OR EXISTS(SELECT 1 FROM workflow_items i WHERE i.id=r.id AND i.state='completed'))",
        resource,
        end,
        start,
    )
    records.extend(
        x
        for x in planned
        if x["resource_id"] == resource and x["start_at"] < end and x["end_at"] > start
    )
    # Peak simultaneous usage across a half-open interval.
    edges = []
    for x in records:
        if x["exclusive"]:
            return 10**12
        edges.extend(
            [
                (max(start, x["start_at"]), x["units"]),
                (min(end, x["end_at"]), -x["units"]),
            ]
        )
    peak = current = 0
    for _, units in sorted(edges):
        current += units
        peak = max(peak, current)
    return peak


def hold(a, assignment, line, hours):
    deadline = min(now() + hours * 3600, line["cutoff"])
    if deadline <= now():
        abort(409)
    if line["resource_id"] is None:
        physical = one(
            "SELECT quantity FROM inventory WHERE listing_id=?", line["listing_id"]
        )["quantity"]
        if stock(line["listing_id"]) + line["units"] > physical:
            abort(409)
    else:
        occupied = load(line["resource_id"], line["start_at"], line["end_at"])
        if (occupied and line["exclusive"]) or occupied + line["units"] > line[
            "capacity"
        ]:
            abort(409)
    execute(
        """INSERT INTO reservations(id,assignment_id,allocation_id,listing_id,resource_id,start_at,end_at,
          units,exclusive,state,expires_at,cutoff) VALUES(?,?,?,?,?,?,?,?,?,'held',?,?)""",
        uid(),
        assignment,
        a,
        line["listing_id"],
        line["resource_id"],
        line["start_at"],
        line["end_at"],
        line["units"],
        line["exclusive"],
        deadline,
        line["cutoff"],
    )


def release_part(part, reason):
    a = one("SELECT * FROM allocations WHERE part_id=?", part)
    if a:
        execute(
            "UPDATE reservations SET state='released' WHERE allocation_id=? AND state IN ('held','committed')",
            a["id"],
        )
        change(a["id"], "cancelled" if reason == "cancelled" else "released", reason)
        from .workflow_deadlines import transition
        transition(part,reason)


def release(key, only=None, reason=""):
    args = [key]
    sql = (
        "UPDATE reservations SET state='released' WHERE allocation_id=? AND "
        + active_clause("reservations")
    )
    if only:
        sql += " AND id=?"
        args.append(only)
    if not execute(sql, *args).rowcount:
        abort(409)
    change(key, "reallocate" if active(key) else "released", "released", reason)


def extend(r, hours, note):
    until = min(r["expires_at"] + hours * 3600, r["cutoff"])
    if (
        r["state"] != "held"
        or r["extended"]
        or r["expires_at"] <= now()
        or until <= r["expires_at"]
    ):
        abort(409)
    execute(
        "UPDATE reservations SET extended=1,expires_at=? WHERE id=?", until, r["id"]
    )
    a = one("SELECT * FROM allocations WHERE id=?", r["allocation_id"])
    change(a["id"], a["state"], "extended", note)


def sweep():
    from datetime import datetime

    from .availability import KTM

    for row in rows(
        "SELECT DISTINCT allocation_id FROM reservations WHERE state='held' AND expires_at<=?",
        now(),
    ):
        key = row["allocation_id"]
        execute(
            "UPDATE reservations SET state='expired' WHERE allocation_id=? AND state='held' AND expires_at<=?",
            key,
            now(),
        )
        change(key, "expired", "expired", system=True)
    for r in active():
        rec = pub.gate(r["listing"])
        date = datetime.fromtimestamp(r["start_at"], KTM).date().isoformat()
        link = one(
            """SELECT pickup, revision=(SELECT max(version) FROM listing_revisions WHERE listing_id=l.listing_id) current
               FROM listing_specifications l WHERE listing_id=?""",
            r["listing_id"],
        )
        if (
            not pub.visible(rec)
            or not link
            or not link["current"]
            or not eligible(r["provider_id"], date)
            or (
                link
                and link["pickup"]
                and link["pickup"] not in points(r["community_id"])
            )
        ):
            execute("UPDATE reservations SET state='released' WHERE id=?", r["id"])
            change(
                r["allocation_id"], "reallocate", "ineligible", r["name"], system=True
            )


def respond(key, accept):
    """Internal transition for an authorized provider or separately delegated actor."""
    sweep()
    r = one(JOIN + " WHERE r.id=?", key)
    if not r or r["state"] != "held" or r["expires_at"] <= now():
        abort(409)
    p = pub.provider(pub.gate(r["listing"]))
    authorize(p)
    auth = "owner" if owner(p) else delegated(p, "allocation")["public_id"]
    a = r["allocation_id"]
    if type(accept) != bool:
        abort(400)
    execute(
        "UPDATE reservations SET state=? WHERE id=?",
        "committed" if accept else "declined",
        key,
    )
    state = one("SELECT state FROM allocations WHERE id=?", a)["state"]
    if accept:
        advance(r)
        if state == "held" and not any(x["state"] == "held" for x in active(a)):
            state = "committed"
    change(
        a,
        state if accept else "reallocate",
        "accepted" if accept else "declined",
        r["name"],
        auth,
    )
