"""Coordinator actions are serialized under the Flask API write transaction."""

import json
from datetime import datetime

from flask import abort, current_app, g

from . import bookings, reservations, rotation
from .allocation import distribute
from .allocation_eligibility import candidates
from .allocation_history import change, timeline
from .allocation_matching import demand, match
from .allocation_validation import get, independent, reviewed, version
from .availability import KTM
from .db import execute, one, rows, uid
from .idempotency import fingerprint
from .notifications import record
from .permissions import coordinator
from .publication import clean, number
from .specifications import specifications
from .validation import choice, fields, text

REASONS = (
    "unavailable",
    "quality",
    "preference",
    "access",
    "pickup",
    "decline",
    "emergency",
    "other",
)
PRIVATE = {"owner", "provider_id", "listing_id", "resource_id", "specification_id"}


def local(key):
    a = get("allocations", key)
    return a, bookings.part(a["part_id"], "coordinator")


def public(row):
    return {k: v for k, v in row.items() if k not in PRIVATE}


def current(a):
    if not a:
        return None
    rev = one(
        "SELECT * FROM allocation_revisions WHERE allocation_id=? AND version=?",
        a["id"],
        a["version"],
    )
    return rev and json.loads(rev["snapshot"])


def summary(p):
    a = one("SELECT * FROM allocations WHERE part_id=?", p["id"])
    terms, items, total = demand(p)
    terms.pop("phone", None)
    policy = rotation.policy(p["community_id"])
    held = []
    events = []
    overrides = []
    proposals = []
    plan = None
    if a:
        key = a["id"]
        held = [
            {
                k: r[k]
                for k in (
                    "id",
                    "position",
                    "name",
                    "quantity",
                    "subtotal",
                    "state",
                    "expires_at",
                    "extended",
                    "cutoff",
                    "listing",
                    "provider",
                )
            }
            for r in reservations.active(key)
        ]
        events = timeline(key)
        plan = current(a)
        for rev in rows(
            "SELECT version,snapshot,created_at FROM allocation_revisions WHERE allocation_id=? ORDER BY version DESC",
            key,
        ):
            proposals.append({**rev, "snapshot": display(json.loads(rev["snapshot"]))})
        for x in rows(
            "SELECT * FROM allocation_overrides WHERE allocation_id=? AND state='pending' AND version=?",
            key,
            a["version"],
        ):
            overrides.append(
                {
                    "id": x["id"],
                    "note": x["note"],
                    "reason": x["reason"],
                    "change": {
                        k: v
                        for k, v in json.loads(x["change"]).items()
                        if k != "digest"
                    },
                    "independent": x["actor"] != g.user["id"],
                }
            )
    possible = specifications(p["community_id"])
    return {
        "id": a and a["id"],
        "version": a["version"] if a else 0,
        "part_version": p["version"],
        "state": a["state"] if a else "draft",
        "reference": p["reference"],
        "community": p["community"],
        "terms": terms,
        "items": items,
        "total": total,
        "policy": policy,
        "held": held,
        "plan": display(plan),
        "events": events,
        "proposals": proposals,
        "overrides": overrides,
        "specifications": [s for s in possible if s["state"] == "approved"],
        "demo": current_app.config["APP_ENV"] in ("testing", "demo"),
    }


def display(plan):
    if not plan:
        return None
    return {**plan, "lines": [public(x) for x in plan["lines"]]}


def validate(a, p):
    from .workflow_validation import check_edit

    check_edit(p["id"], "allocation")
    version(a or {"version": 0})
    if (
        p["status"] != "awaiting_allocation"
        or number(g.data.get("part_version"), 1) != p["version"]
    ):
        abort(409)


def start(p, action):
    a = one("SELECT * FROM allocations WHERE part_id=?", p["id"])
    validate(a, p)
    if not a:
        key = uid()
        execute(
            "INSERT INTO allocations(id,part_id,state) VALUES(?,?,'draft')",
            key,
            p["id"],
        )
        a = get("allocations", key)
    if action == "match":
        fields("version", "part_version", "specification", "position", "checked")
        if any(
            r["position"] == g.data.get("position")
            for r in reservations.active(a["id"])
        ):
            abort(409)
        change(a["id"], "draft", "matched", match(p))
    else:
        fields("version", "part_version")
        propose(a, p)
    return receipt(a, p)


def receipt(a, p):
    return {"_parent": p["request_id"], "id": a["id"]}


def select_shares(p, x, terms, declined, planned, existing, left, forced):
    used = {r["provider"] for r in existing}
    if not left:
        return [], [], [], 0, False
    options, rejected = candidates(p, x, terms, declined, planned)
    # Kitchens must be able to serve the same meal at a common time.
    times = [None]
    if x["category"] == "meal" and x["unit"] != "group":
        if existing:
            stamp = datetime.fromtimestamp(existing[0]["start_at"], KTM)
            times = [stamp.hour * 60 + stamp.minute]
        else:
            times = sorted({c["start"] for c in options}) or [None]
    best = None
    for start in times[:120]:
        choices, excluded = (
            (options, rejected)
            if start is None
            else candidates(p, x, terms, declined, planned, start)
        )
        for c in choices:
            c["guests"] = terms["guests"]
        lines, gap, unknown = distribute(
            left, choices, forced.get("listing"), forced.get("quantity"), used
        )
        if best is None or gap < best[3]:
            best = (choices, excluded, lines, gap, unknown)
        if not gap:
            break
    choices, excluded, lines, gap, unknown = best
    if not gap and x["category"] == "stay":
        places = sum(r["units"] for r in existing + lines)
        if places < terms["guests"] or (
            x["unit"] == "room_night" and x["quantity"] > terms["guests"]
        ):
            unknown = True
    return choices, excluded, lines, gap, unknown or (bool(gap) and len(times) > 120)


def calculate(a, p, override=None):
    policy = rotation.policy(p["community_id"])
    if not policy:
        abort(409)
    terms, items, total = demand(p)
    held = reservations.active(a["id"])
    declined = {
        (r["position"], r["provider_id"])
        for r in rows(
            reservations.JOIN
            + " WHERE r.allocation_id=? AND r.state='declined' AND v.request_revision=?",
            a["id"],
            p["revision"],
        )
    }
    plan = {
        "lines": [],
        "items": [],
        "policy": policy["id"],
        "override": override,
        "held": [x["id"] for x in held],
        "unresolved": False,
        "missing": False,
        "total": total,
    }
    for x in items:
        pos = x["position"]
        existing = [r for r in held if r["position"] == pos]
        left = x["quantity"] - sum(r["quantity"] for r in existing)
        if left < 0:
            abort(409)
        used = {r["provider"] for r in existing}
        forced = override if override and override["position"] == pos else {}
        choices, rejected, selected, missing, unknown = select_shares(
            p, x, terms, declined, plan["lines"], existing, left, forced
        )
        if forced and (
            not selected
            or selected[0]["listing"] != forced["listing"]
            or selected[0]["quantity"] != forced["quantity"]
        ):
            abort(409)
        if not missing and sum(r["subtotal"] for r in existing + selected) != x["cost"]:
            unknown = True
        plan["lines"].extend(selected)
        plan["missing"] |= bool(missing)
        plan["unresolved"] |= unknown or not x["specification"]
        plan["items"].append(
            {
                "position": pos,
                "missing": missing,
                "unknown": unknown,
                "choices": [
                    {
                        k: y[k]
                        for k in (
                            "listing",
                            "name",
                            "available",
                            "turn",
                            "rank",
                            "minimum",
                            "increment",
                            "start",
                            "end",
                        )
                    }
                    for y in choices
                    if y["provider"] not in used
                ],
                "excluded": rejected,
            }
        )
    if override and not any(x["reason"] == "override" for x in plan["lines"]):
        abort(409)
    plan["subtotal"] = sum(x["subtotal"] for x in plan["lines"] + held)
    plan["fees"] = sum(f["amount"] for f in terms.get("fees", []))
    if plan["subtotal"] + plan["fees"] > total:
        plan["unresolved"] = True
    return plan


def propose(a, p, override=None, expected=None, authority=None):
    plan = calculate(a, p, override)
    if expected and fingerprint(plan) != expected:
        abort(409)
    state = (
        "unresolved"
        if plan["unresolved"]
        else "shortage"
        if plan["missing"]
        else "proposed"
    )
    if not plan["lines"] and not plan["missing"]:
        abort(409)
    change(
        a["id"],
        state,
        "proposal",
        authority=authority or coordinator(p["community_id"])["public_id"],
    )
    rid = uid()
    execute(
        """INSERT INTO allocation_revisions(id,allocation_id,version,request_revision,part_version,actor,snapshot)
        VALUES(?,?,?,?,?,?,?)""",
        rid,
        a["id"],
        a["version"] + 1,
        p["revision"],
        p["version"],
        g.user["id"],
        json.dumps(plan),
    )
    for x in plan["lines"]:
        execute(
            "INSERT INTO allocation_assignments VALUES(?,?,?,?,?,?,?,?,?)",
            uid(),
            rid,
            x["position"],
            x["listing_id"],
            x["provider_id"],
            p["community_id"],
            x["specification"],
            x["quantity"],
            x["subtotal"],
        )


def approve(a, p):
    fields("version", "part_version", "partial")
    plan = current(a)
    if (
        not plan
        or one(
            "SELECT 1 FROM allocation_overrides WHERE allocation_id=? AND version=? AND state='pending'",
            a["id"],
            a["version"],
        )
        or not plan["lines"]
        or plan["unresolved"]
        or (plan["missing"] and g.data.get("partial") is not True)
    ):
        abort(409)
    fresh = calculate(a, p, plan["override"])
    if fresh != plan:
        abort(409)
    hours = rotation.policy(p["community_id"])["hold_hours"]
    for x in plan["lines"]:
        if x["owner"] == g.user["id"]:
            abort(403)
        assignment = one(
            """SELECT a.id FROM allocation_assignments a JOIN allocation_revisions v ON v.id=a.revision_id
            WHERE v.allocation_id=? AND v.version=? AND a.position=? AND a.listing_id=?""",
            a["id"],
            a["version"],
            x["position"],
            x["listing_id"],
        )
        reservations.hold(a["id"], assignment["id"], x, hours)
    state = "partially_held" if plan["missing"] else "held"
    change(a["id"], state, state, authority=coordinator(p["community_id"])["public_id"])
    record(p, state, "coordinator")
    from .workflow_deadlines import begin

    begin(p, a["id"], plan["missing"])


def override(a, p):
    if not current(a):
        abort(409)
    fields(
        "version", "part_version", "position", "listing", "quantity", "reason", "note"
    )
    reason = choice("reason", REASONS)
    note = text("note", 300)
    edit = {
        "position": number(g.data.get("position")),
        "listing": clean(g.data.get("listing"), 80, True),
        "quantity": number(g.data.get("quantity"), 1, 1000000),
    }
    plan = calculate(a, p, edit)
    conflict = any(x["owner"] == g.user["id"] for x in plan["lines"])
    pending = conflict or reason in ("emergency", "other")
    edit_data = edit | {"digest": fingerprint(plan)}
    execute(
        """INSERT INTO allocation_overrides(id,allocation_id,version,actor,reason,note,change,state)
           VALUES(?,?,?,?,?,?,?,?)""",
        uid(),
        a["id"],
        a["version"],
        g.user["id"],
        reason,
        note,
        json.dumps(edit_data),
        "pending" if pending else "approved",
    )
    from .allocation_history import event

    event(
        a["id"],
        "override_pending" if pending else "override",
        reason + " · " + note,
        coordinator(p["community_id"])["public_id"],
    )
    if not pending:
        propose(a, p, edit)


def review_override(row, a, p):
    from .workflow_validation import check_edit

    check_edit(p["id"], "allocation")
    fields("approve")
    independent(p["community_id"], row["actor"])
    state = reviewed()
    if (
        row["state"] != "pending"
        or row["version"] != a["version"]
        or p["status"] != "awaiting_allocation"
        or g.user["id"] == p["owner_id"]
    ):
        abort(409)
    edit = json.loads(row["change"])
    expected = edit.pop("digest")
    if state == "approved":
        if any(x["owner"] == g.user["id"] for x in calculate(a, p, edit)["lines"]):
            abort(403)
        propose(a, p, edit, expected, g.user["public_id"])
    execute(
        "UPDATE allocation_overrides SET state=?,reviewer=? WHERE id=?",
        state,
        g.user["id"],
        row["id"],
    )
    from .allocation_history import event

    event(a["id"], "override_" + state, row["reason"])
    return {"reviewed": True}


def modify(a, p, action):
    validate(a, p)
    if action == "approve":
        approve(a, p)
    elif action == "override":
        override(a, p)
    elif action == "release":
        fields("version", "part_version", "note")
        reservations.release(a["id"], reason=text("note", 300))
    elif action == "requote":
        fields("version", "part_version", "note")
        note = text("note", 300)
        reservations.release_part(p["id"], "requote")
        execute(
            "DELETE FROM request_item_matches WHERE part_id=? AND revision=?",
            p["id"],
            p["revision"],
        )
        bookings.transition(p, "awaiting_quote", "requote", note)
    else:
        fields("version", "part_version")
        propose(a, p)
    return receipt(a, p)
