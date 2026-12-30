"""Read models for the three task screens and community-level actions."""

import json

from flask import abort, current_app, g

from . import bookings, confirmation, reservations
from .allocation_matching import demand
from .db import execute, one, rows
from .permissions import delegated, owner
from .publication import active, data_for, profile, visible
from .security import now
from .validation import text
from .workflow_deadlines import release
from .workflow_history import event, history
from .workflow_validation import (
    CLOSED,
    LIVE,
    WAIT,
    current,
    items,
    receipt,
    version,
)


def pick(row, keys):
    return {k: row[k] for k in keys.split()}


def task(i, w, local=False):
    result = pick(
        i,
        "id title category unit quantity amount actual state start_at end_at expires_at created_at delivered_at completed_at position",
    )
    if local:
        p = one("SELECT * FROM providers WHERE id=?", i["provider_id"])
        result.update(
            name=i["name"],
            assisted=bool(active(p) and not owner(p) and delegated(p, "allocation")),
        )
        result["response"] = one(
            """SELECT r.accepted,r.reason,r.recorded,u.display_name actor,e.reference,e.method,e.responded
           FROM provider_responses r JOIN users u ON u.id=r.actor LEFT JOIN assisted_response_evidence e ON e.item_id=r.item_id WHERE r.item_id=?""",
            i["id"],
        )
    return result


def basic(w):
    return pick(
        w,
        "reference community part_id state version starts deadline confirmed_at consent_due updated kind",
    ) | {"now": now(), "poll": current_app.config["WORKFLOW_POLL_SECONDS"]}


def provider_task(i, w):
    if i["state"] in ("declined", "released", "expired"):
        return {
            "reference": w["reference"],
            "community": w["community"],
            "state": i["state"],
            "now": now(),
            "task": task(i, w),
            "requirements": {},
            "events": [],
        }
    p = one(bookings.PART + " WHERE p.id=?", w["part_id"])
    terms, _ = bookings.current(p, w["revision"])
    if p["status"] == "awaiting_allocation" and p["revision"] == w["revision"]:
        terms, _, _ = demand(p)
    out = basic(w)
    out.pop("part_id")
    out["task"] = task(i, w)
    out["requirements"] = {
        k: terms[k]
        for k in ("guests", "place", "pickup_start", "pickup_end")
        if k in terms
    }
    if i["category"] == "meal":
        dietary = one(
            "SELECT dietary FROM listing_planning_details WHERE listing_id=?",
            i["listing_id"],
        )
        out["requirements"]["diet"] = dietary["dietary"] if dietary else ""
    out["events"] = history(w, item=i["id"])
    return out


def detail(w, local):
    result = basic(w)
    result["events"] = history(w, local)
    shares = items(w)
    result["items"] = [task(i, w, local) for i in shares]
    if not local and (w["state"] == "consent" or w["confirmed_at"]):
        for row, i in zip(result["items"], shares, strict=True):
            rec = profile("provider", i["provider_id"])
            if visible(rec):
                row["public_provider"] = data_for(rec).get("title", "")
    if not local:
        # Visitors review the schedule and approved line price, never a provider's share.
        for i in result["items"]:
            for k in ("amount", "created_at", "expires_at"):
                i.pop(k, None)
        result["items"] = [
            i
            for i in result["items"]
            if i["state"] not in ("declined", "released", "expired")
        ]
    result["lines"] = []
    p = one(bookings.PART + " WHERE p.id=?", w["part_id"])
    if p["status"] == "awaiting_allocation" and w["state"] != "revised":
        terms, lines, total = demand(p)
        result.update(
            total=total,
            guests=terms["guests"],
            place=terms.get("place", ""),
            terms={
                k: terms[k]
                for k in ("includes", "excludes", "fees", "pickup_start", "pickup_end")
                if k in terms
            },
        )
        for x in lines:
            result["lines"].append(
                pick(x, "position title quantity unit price cost")
                | {
                    "covered": sum(
                        i["quantity"]
                        for i in current(w)
                        if i["position"] == x["position"]
                    ),
                    "description": x.get("description", ""),
                }
            )
    v = confirmation.latest(w)
    if v and (w["state"] == "consent" or w["confirmed_at"]):
        result["verification"] = v["id"]
        result["rules"] = json.loads(v["content"])
    if not local:
        result["feedback"] = rows(
            "SELECT id,position,score,comment,tags,state,version,created FROM visitor_feedback WHERE part_id=? AND cycle=?",
            w["part_id"],
            w["cycle"],
        )
        from .feedback import eligible

        result["eligible"] = eligible(w)
    return result


def action(w, op, role):
    if op == "verify":
        return confirmation.verify(w)
    if op == "consent":
        return confirmation.consent(w)
    if op == "reconfirm":
        version(w)
        if w["state"] != "reconfirm":
            abort(409)
        execute(
            "INSERT INTO reconfirmations VALUES(?,?,?,?)",
            w["part_id"],
            w["cycle"],
            g.user["id"],
            now(),
        )
        event(w, "reconfirmed", "confirmed")
        return receipt(w)
    version(w, "reason")
    reason = text("reason", 300)
    state = w["state"]
    if state in CLOSED or state == "disputed":
        abort(409)
    if op == "cancel":
        if any(i["state"] in ("delivered", "completed") for i in current(w)) or (
            w["confirmed_at"] and now() >= w["starts"]
        ):
            abort(409)
        release(w, "cancelled")
        p = bookings.part(w["part_id"], role)
        bookings.invalidate(p, "cancelled")
        event(
            w,
            "late_cancel"
            if w["confirmed_at"] and w["starts"] - now() <= 86400
            else "cancelled",
            "cancelled",
            note=reason,
        )
        bookings.transition(p, "cancelled")
    elif op == "suspend":
        if state == "suspended":
            abort(409)
        execute(
            "UPDATE booking_workflows SET prior=state WHERE part_id=?", w["part_id"]
        )
        event(w, "suspended", "suspended", note=reason)
    elif op == "resume":
        if state != "suspended":
            abort(409)
        target = w["prior"] or "reallocate"
        missing = any(
            sum(i["quantity"] for i in current(w) if i["position"] == line["position"])
            != line["quantity"]
            for line in demand(bookings.part(w["part_id"], "coordinator"))[1]
        )
        if missing and not w["confirmed_at"]:
            target = "reallocate"
        if missing and w["confirmed_at"]:
            if now() >= w["starts"]:
                abort(409)
            target = "reallocate"
            execute(
                "UPDATE booking_workflows SET confirmed_at=NULL,consent_due=NULL WHERE part_id=?",
                w["part_id"],
            )
        event(w, "resumed", target, note=reason)
    elif op == "no-show":
        if (
            state not in LIVE
            or now() < w["starts"] + 1800
            or any(i["state"] in ("delivered", "completed") for i in current(w))
        ):
            abort(409)
        release(w, "no_show")
        event(w, "no_show", "no_show", note=reason)
    elif op == "changes":
        if state not in WAIT:
            abort(409)
        p = bookings.part(w["part_id"], role)
        reservations.release_part(p["id"], "requote")
        execute(
            "DELETE FROM request_item_matches WHERE part_id=? AND revision=?",
            p["id"],
            p["revision"],
        )
        bookings.transition(p, "awaiting_quote", "requote", reason)
    else:
        abort(404)
    return receipt(w)
