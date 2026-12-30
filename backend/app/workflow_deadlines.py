"""Synchronize protected shares with the source reservations under BEGIN IMMEDIATE."""

from . import reservations
from .allocation_history import change
from .allocation_matching import demand
from .db import execute, one, rows
from .idempotency import fingerprint
from .security import now
from .workflow_history import event
from .workflow_validation import WAIT, WORK, current, find


def digest(p):
    terms, lines, total = demand(p)
    accepted = one(
        "SELECT id FROM request_quotes WHERE part_id=? AND revision=? AND result='accepted' ORDER BY version DESC LIMIT 1",
        p["id"],
        p["revision"],
    )
    return fingerprint([p["revision"], accepted, terms, lines, total])


def begin(p, aid, partial):
    held = reservations.active(aid)
    w = find(p["id"])
    deadline = min(now() + 48 * 3600, min(i["cutoff"] for i in held))
    starts = min(i["start_at"] for i in held)
    terms_hash = digest(p)
    if not w:
        execute(
            """INSERT INTO booking_workflows(part_id,allocation_id,revision,state,deadline,starts,terms_hash,updated)
        VALUES(?,?,?,'responses',?,?,?,?)""",
            p["id"],
            aid,
            p["revision"],
            deadline,
            starts,
            terms_hash,
            now(),
        )
    elif w["state"] == "revised":
        execute(
            """UPDATE booking_workflows SET cycle=cycle+1,revision=?,deadline=?,starts=?,terms_hash=?,confirmed_at=NULL,
          consent_due=NULL,prior=NULL WHERE part_id=?""",
            p["revision"],
            deadline,
            starts,
            terms_hash,
            p["id"],
        )
    else:
        from flask import abort

        if (
            w["state"] not in WAIT
            or w["deadline"] <= now()
            or w["terms_hash"] != terms_hash
        ):
            abort(409)
        execute(
            "UPDATE booking_workflows SET deadline=min(deadline,?),starts=? WHERE part_id=?",
            deadline,
            starts,
            p["id"],
        )
    w = find(p["id"])
    _, lines, _ = demand(p)
    for r in held:
        line = next(l for l in lines if l["position"] == r["position"])
        execute(
            """INSERT INTO workflow_items(id,part_id,cycle,position,provider_id,title,category,unit,quantity,amount,state)
          VALUES(?,?,?,?,?,?,?,?,?,?,'offered') ON CONFLICT(id) DO NOTHING""",
            r["id"],
            p["id"],
            w["cycle"],
            r["position"],
            r["provider_id"],
            line["title"],
            line["category"],
            line["unit"],
            r["quantity"],
            r["subtotal"],
        )
    event(w, "assigned", "shortage" if partial else "responses")


def transition(part, reason):
    w = find(part)
    if not w:
        return
    state = "cancelled" if reason == "cancelled" else "revised"
    execute(
        "UPDATE workflow_items SET state=? WHERE part_id=? AND cycle=? AND state IN ('offered','accepted','ready')",
        "cancelled" if state == "cancelled" else "released",
        part,
        w["cycle"],
    )
    if w["state"] != state:
        event(w, reason, state)


def release(w, state, system=False):
    execute(
        "UPDATE reservations SET state='released' WHERE allocation_id=? AND state IN ('held','committed')",
        w["allocation_id"],
    )
    execute(
        "UPDATE workflow_items SET state=? WHERE part_id=? AND cycle=? AND state IN ('offered','accepted','ready')",
        state,
        w["part_id"],
        w["cycle"],
    )
    change(w["allocation_id"], "released", "released", system=system)


def synchronize():
    for w in rows(
        WORK
        + " WHERE w.state NOT IN ('cancelled','completed','no_show','expired','revised')"
    ):
        if (
            w["state"] in WAIT or (w["state"] == "suspended" and not w["confirmed_at"])
        ) and min(w["deadline"], w["consent_due"] or w["deadline"]) <= now():
            release(w, "expired", True)
            event(w, "expired", "expired", system=True)
            continue
        for i in current(w):
            if i["reservation"] in ("released", "expired", "declined") and i[
                "state"
            ] in ("offered", "accepted", "ready"):
                execute(
                    "UPDATE workflow_items SET state=? WHERE id=?",
                    i["reservation"],
                    i["id"],
                )
                state = "reallocate" if w["state"] in WAIT else "suspended"
                if w["state"] == "disputed":
                    state = "disputed"
                event(
                    w,
                    "timeout" if i["reservation"] == "expired" else "replacement",
                    state,
                    i["id"],
                    system=True,
                )
        w = find(w["part_id"])
        if (
            w["state"] == "confirmed"
            and w["confirmed_at"] < w["starts"] - 86400 <= now()
            and not one(
                "SELECT 1 FROM reconfirmations WHERE part_id=? AND cycle=?",
                w["part_id"],
                w["cycle"],
            )
        ):
            event(w, "reminder", "reconfirm", system=True)


def process():
    reservations.sweep()
    synchronize()
    from .notifications import expire

    expire()
