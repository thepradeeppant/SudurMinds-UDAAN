import json

from flask import abort, g

from . import bookings, reservations
from . import publication as pub
from .allocation_matching import demand
from .db import execute, one, uid
from .idempotency import fingerprint
from .permissions import membership
from .request_workflow import check_budget
from .security import now
from .workflow_deadlines import digest
from .workflow_history import event
from .workflow_validation import current, receipt, version


def rules(w):
    result = []
    sources = [pub.profile("community", w["community_id"])]
    for i in current(w):
        sources.append(
            one("SELECT * FROM publication_permissions WHERE id=?", i["listing_id"])
        )
    for rec in sources:
        data = pub.data_for(rec)
        result.append(
            {k: data.get(k, "") for k in ("title", "rules", "etiquette", "photography")}
            | {"version": rec["version"]}
        )
    return result


def check(w):
    p = one(bookings.PART + " WHERE p.id=?", w["part_id"])
    if (
        p["status"] != "awaiting_allocation"
        or w["deadline"] <= now()
        or w["terms_hash"] != digest(p)
    ):
        abort(409)
    _, lines, total = demand(p)
    check_budget(p, total)
    shares = current(w)
    if not shares or not pub.visible(pub.profile("community", p["community_id"])):
        abort(409)
    if (
        one("SELECT state FROM allocations WHERE id=?", w["allocation_id"])["state"]
        != "committed"
    ):
        abort(409)
    if {x["position"] for x in shares} != {x["position"] for x in lines}:
        abort(409)
    for line in lines:
        group = [x for x in shares if x["position"] == line["position"]]
        if (
            sum(x["quantity"] for x in group) != line["quantity"]
            or sum(x["amount"] for x in group) != line["cost"]
        ):
            abort(409)
        for x in group:
            if (
                x["state"] != "accepted"
                or x["reservation"] != "committed"
                or x["cutoff"] <= now()
            ):
                abort(409)
            response = one(
                """SELECT r.actor,e.authority FROM provider_responses r LEFT JOIN assisted_response_evidence e
                   ON e.item_id=r.item_id WHERE r.item_id=? AND r.accepted=1""",
                x["id"],
            )
            if not response:
                abort(409)
            if response["authority"]:
                member = membership(w["community_id"], "coordinator", response["actor"])
                if not member or not one(
                    """SELECT 1 FROM allocation_delegations
                  WHERE public_id=? AND membership_id=? AND provider_id=? AND permission='allocation'
                  AND revoked_at IS NULL AND expires_at>?""",
                    response["authority"],
                    member["id"],
                    x["provider_id"],
                    now(),
                ):
                    abort(409)
            elif response["actor"] != x["owner_user_id"] or not membership(
                w["community_id"], "provider", response["actor"]
            ):
                abort(409)
            rec = one(
                "SELECT * FROM publication_permissions WHERE id=?", x["listing_id"]
            )
            if not pub.visible(rec):
                abort(409)
            detail = one("SELECT price,unit FROM listings WHERE id=?", x["listing_id"])
            if detail["price"] != line["price"] or detail["unit"] != line["unit"]:
                abort(409)
            if x["category"] == "product":
                if (
                    reservations.stock(x["listing_id"])
                    > one(
                        "SELECT quantity FROM inventory WHERE listing_id=?",
                        x["listing_id"],
                    )["quantity"]
                ):
                    abort(409)
            else:
                row = one("SELECT * FROM reservations WHERE id=?", x["id"])
                from datetime import datetime

                from .availability import KTM

                start = datetime.fromtimestamp(x["start_at"], KTM)
                date = start.date().isoformat()
                minute = start.hour * 60 + start.minute
                cap = one(
                    """SELECT capacity FROM availability_rules WHERE listing_id=? AND resource_id=? AND first_day<=? AND last_day>=?
                  AND (weekday IS NULL OR weekday=?) AND start_min<=? AND end_min>=?""",
                    x["listing_id"],
                    row["resource_id"],
                    date,
                    date,
                    start.weekday(),
                    minute,
                    minute + (x["end_at"] - x["start_at"]) // 60,
                )
                if not cap or one(
                    "SELECT 1 FROM availability_exceptions WHERE listing_id=? AND day=?",
                    x["listing_id"],
                    date,
                ):
                    abort(409)
                if row["exclusive"]:
                    if row["units"] > cap["capacity"] or one(
                        """SELECT 1 FROM reservations r WHERE id<>? AND resource_id=? AND start_at<? AND end_at>? AND """
                        + reservations.active_clause(),
                        x["id"],
                        row["resource_id"],
                        x["end_at"],
                        x["start_at"],
                    ):
                        abort(409)
                elif (
                    reservations.load(row["resource_id"], x["start_at"], x["end_at"])
                    > cap["capacity"]
                ):
                    abort(409)
    return fingerprint(
        [
            w["terms_hash"],
            rules(w),
            [(x["id"], x["quantity"], x["amount"]) for x in shares],
        ]
    )


def verify(w):
    version(w, "checked")
    if w["state"] != "verification" or g.data.get("checked") is not True:
        abort(409)
    if any(x["owner_user_id"] == g.user["id"] for x in current(w)):
        abort(403)
    key = uid()
    execute(
        "INSERT INTO coordinator_verifications VALUES(?,?,?,?,?,?)",
        key,
        w["part_id"],
        w["version"],
        g.user["id"],
        check(w),
        now(),
    )
    execute("INSERT INTO booking_rule_snapshots VALUES(?,?)", key, json.dumps(rules(w)))
    execute(
        "UPDATE booking_workflows SET consent_due=? WHERE part_id=?",
        min(now() + 43200, w["deadline"]),
        w["part_id"],
    )
    event(w, "verified", "consent")
    return receipt(w)


def latest(w):
    return one(
        """SELECT v.id,v.digest,v.actor,s.content FROM coordinator_verifications v JOIN booking_rule_snapshots s ON s.verification=v.id
        WHERE v.part_id=? ORDER BY v.version DESC LIMIT 1""",
        w["part_id"],
    )


def consent(w):
    version(w, "verification", "agree", "rules")
    if (
        w["state"] != "consent"
        or w["consent_due"] <= now()
        or g.data.get("agree") is not True
        or g.data.get("rules") is not True
    ):
        abort(409)
    v = latest(w)
    if (
        not v
        or not membership(w["community_id"], "coordinator", v["actor"])
        or v["id"] != g.data.get("verification")
        or v["digest"] != check(w)
    ):
        abort(409)
    execute(
        "INSERT INTO booking_consents VALUES(?,?,?,?)",
        v["id"],
        g.user["id"],
        now(),
        w["version"],
    )
    execute(
        "UPDATE booking_workflows SET confirmed_at=?,consent_due=NULL WHERE part_id=?",
        now(),
        w["part_id"],
    )
    event(w, "confirmed", "confirmed")
    return receipt(w)
