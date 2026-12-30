from collections import Counter, defaultdict
from datetime import datetime

from flask import abort, request

from .availability import DAY, KTM, day, local_now
from .db import rows
from .provenance import origin
from .reconciliation import totals
from .security import now


def period():
    today = local_now().date()
    first = day(request.args.get("from", today.replace(day=1).isoformat()))
    last = day(request.args.get("to", today.isoformat()))
    if first > last or (last - first).days > 366:
        abort(400)
    return first, last


def summary(data, first, last):
    def within(stamp):
        return (
            stamp is not None
            and first <= datetime.fromtimestamp(stamp, KTM).date() <= last
        )

    result = Counter()
    categories = Counter()
    providers = defaultdict(Counter)
    products = Counter()
    visits = {}
    paid = Counter()
    participating = set()
    households = {}
    unknown = set()
    roles = defaultdict(set)
    details = []
    for x in data:
        if x["blocked"]:
            result["under_review"] += x["completed"]
            continue
        provider = x["provider_key"]
        activity = [e for e in x["events"] if e["approved"] and within(e["verified"])]
        movement = totals(x, activity)
        completed = within(x["at"])
        if within(x["visit"]):
            visits[x["part"]] = (x["organizer"], x["kind"], x["guests"])
        if completed:
            participating.add(provider)
            for k in ("quoted", "confirmed", "completed"):
                result[k] += x[k]
            if x["category"] == "product":
                products[(x["title"], x["unit"])] += x["quantity"]
        if not activity and not completed:
            continue
        for k in ("net", "gross", "refunded", "received", "reversed"):
            result[k] += movement[k]
        paid[x["part"]] += movement["net"]
        categories[x["category"]] += movement["net"]
        p = providers[provider]
        p["net"] += movement["net"]
        p["received"] += movement["received"]
        p["name"] = x["name"]
        if movement["received"] > 0:
            roles[provider].add("stay" if x["category"] == "stay" else "other")
            if x["household"] and x["household_status"] == "active":
                households[provider] = x["household"]
            else:
                unknown.add(provider)
        details.append(
            {
                "reference": x["reference"],
                "category": x["category"],
                "provider": x["name"],
                "net": movement["net"],
                "received": movement["received"],
            }
        )
    paid = {k for k, v in paid.items() if v > 0}
    organizers = Counter(o for o, k, n in visits.values())
    earning = {k for k, p in providers.items() if p["received"] > 0}
    result.update(
        {
            "visits": len(visits),
            "guests": sum(n for o, k, n in visits.values()),
            "groups": sum(k == "group" for o, k, n in visits.values()),
            "individual": sum(k == "saved" for o, k, n in visits.values()),
            "organizers": len(organizers),
            "repeat": sum(n > 1 for n in organizers.values()),
            "earning": len(earning),
            "participating": len(participating),
            "households": len({v for k, v in households.items() if k in earning}),
            "unknown": len(unknown & earning),
            "nonstay": sum(roles[k] == {"other"} for k in earning),
            "mixed": sum(len(roles[k]) > 1 for k in earning),
        }
    )
    return {
        "from": str(first),
        "to": str(last),
        "origin": origin(),
        "metrics": dict(result),
        "categories": dict(categories),
        "average": (result["net"] + len(paid) // 2) // len(paid) if paid else None,
        "providers": list(providers.values()),
        "details": details,
        "products": [
            {"name": t, "unit": u, "quantity": q} for (t, u), q in products.items()
        ],
    }


def open_estimates(cid):
    """Current unfulfilled local line items only. Never reported as revenue."""
    from . import bookings

    if origin() == "pilot" or any(
        request.args.get(k) for k in ("provider_key", "category")
    ):
        return None
    result = {"quoted": 0, "confirmed": 0}
    for part in rows(
        bookings.PART
        + """LEFT JOIN booking_workflows w ON w.part_id=p.id
        WHERE p.community_id=? AND p.status IN ('quoted','awaiting_allocation')
        AND (w.state IS NULL OR w.state NOT IN ('cancelled','expired','no_show','disputed','suspended','completed'))""",
        cid,
    ):
        quote = next(
            (
                q
                for q in bookings.quotes(part)
                if q["revision"] == part["revision"]
                and (
                    q["result"] == "accepted"
                    or (q["result"] == "open" and q["expires_at"] > now())
                )
            ),
            None,
        )
        if not quote and (part["status"] == "quoted" or part["kind"] == "group"):
            continue
        lines = quote["items"] if quote else bookings.current(part)[1]
        remaining = rows(
            """SELECT w.confirmed_at,coalesce(sum(CASE WHEN i.state='completed' THEN i.amount ELSE 0 END),0) done
            FROM booking_workflows w LEFT JOIN workflow_items i ON w.part_id=i.part_id
            AND w.cycle=i.cycle WHERE w.part_id=? GROUP BY w.part_id""",
            part["id"],
        )
        amount = (bookings.amount(lines) or 0) - (
            remaining[0]["done"] if remaining else 0
        )
        result["quoted"] += max(amount, 0)
        if remaining and remaining[0]["confirmed_at"]:
            result["confirmed"] += max(amount, 0)
    return result


def report(data):
    first, last = period()
    filtered = [
        x
        for x in data
        if all(
            not request.args.get(k) or request.args[k] == x[k]
            for k in ("provider_key", "category")
        )
    ]
    r = summary(filtered, first, last)
    until = first.replace(day=1) - DAY
    prev = summary(filtered, until.replace(day=1), until)
    r["previous"] = prev["metrics"] if prev["details"] else None
    # Open balances are as of now, independent of the selected event period.
    r["balances"] = {
        k: sum(x[k] for x in filtered if not x["blocked"])
        for k in ("net", "outstanding", "received", "unsettled", "pending", "held")
    }
    return r
