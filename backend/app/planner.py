"""Request validation, deterministic bounded search, and authoritative recalculation."""

from datetime import datetime, timedelta

from flask import abort, current_app

from . import impact, ranking, scheduling
from .availability import KTM, local_now
from .marketplace import TAGS
from .pricing import COSTS
from .publication import clean, number
from .security import now

ACCESS = ("step_free", "wheelchair", "toilets", "seating", "children")
LIMIT = 96


def member(value, choices):
    if not isinstance(value, str) or value not in choices:
        abort(400)
    return value


def strings(values, choices=None):
    if (
        not isinstance(values, list)
        or len(values) > 12
        or any(not isinstance(k, str) or not 1 <= len(k) <= 80 for k in values)
        or len(set(values)) != len(values)
    ):
        abort(400)
    if choices and not set(values) <= set(choices):
        abort(400)
    return values


def validate(raw):
    if not isinstance(raw, dict):
        abort(400)
    p = {
        "window_start": 420,
        "window_end": 1140,
        "latest": 1439,
        "required": [],
        "access": [],
        "prefer_access": [],
        "diet": "",
        "diet_required": False,
        "rooms": None,
        "accommodation": "none",
    } | raw
    for key in ("origin", "destination", "departure"):
        p[key] = clean(p.get(key), 80, True)
    if p["origin"] == p["destination"]:
        abort(400)
    try:
        departure = datetime.strptime(p["departure"], "%Y-%m-%dT%H:%M").replace(
            tzinfo=KTM
        )
    except ValueError:
        abort(400)
    if not 1970 <= departure.year <= 9997:
        abort(400)
    for k, choices in {
        "mode": ranking.WEIGHTS,
        "budget_basis": ("group", "person"),
        "scope": ("trip", "stop"),
        "transport": ("car", "taxi"),
        "accommodation": ("community", "own", "none"),
    }.items():
        member(p.get(k), choices)
    for k, low, high in [
        ("days", 1, 3),
        ("travellers", 1, 50),
        ("limit", 0, 180),
        ("budget_paisa", 0, 10**10),
        ("window_start", 0, 1439),
        ("window_end", 1, 1440),
        ("latest", 1, 1440),
    ]:
        number(p.get(k), low, high)
    if p["window_start"] >= min(p["window_end"], p["latest"]) or (p["days"] > 1) == (
        p["accommodation"] == "none"
    ):
        abort(400)
    if p["rooms"] is not None:
        number(p["rooms"], 1, 50)
    if (
        not 1
        <= len(strings(p.get("selected")))
        <= current_app.config["ROUTING_MAX_STOPS"]
    ):
        abort(400)
    for k in ("interests", "required", "access", "prefer_access"):
        strings(p.get(k), TAGS if k in ("interests", "required") else ACCESS)
    p["diet"] = clean(p["diet"], 80)
    if type(p["diet_required"]) != bool or (p["diet_required"] and not p["diet"]):
        abort(400)
    if set(p) - {
        "origin",
        "destination",
        "departure",
        "selected",
        "scope",
        "transport",
        "limit",
        "days",
        "travellers",
        "budget_paisa",
        "budget_basis",
        "mode",
        "accommodation",
        "window_start",
        "window_end",
        "latest",
        "required",
        "interests",
        "access",
        "prefer_access",
        "diet",
        "diet_required",
        "rooms",
    }:
        abort(400)
    return p, departure


def expenses(values, p):
    if not isinstance(values, dict) or set(values) - set(COSTS):
        abort(400)
    result = {"transport": None, "park": None, "tax": None, "other": 0}
    if p["accommodation"] == "own":
        result["lodging"] = None
    if set(values) - set(result):
        abort(400)
    for k, v in values.items():
        result[k] = None if v is None else number(v, 0, 10**10)
    return result


def items(raw, days):
    if not isinstance(raw, list) or len(raw) > 64:
        abort(400)
    for x in raw:
        if (
            not isinstance(x, dict)
            or set(x) != {"id", "day", "start", "quantity", "locked"}
            or type(x["locked"]) != bool
        ):
            abort(400)
        clean(x["id"], 80, True)
        number(x["day"], 1, days)
        number(x["start"], 0, 1439)
        number(x["quantity"], 1, 1000000)
    return raw


class Planner:
    def __init__(self, raw, fees):
        self.p, self.departure = validate(raw)
        self.expenses = expenses(fees, self.p)
        self.stops, self.route, self.issues = scheduling.journey(self.p)
        self.map_data = self.route.pop("map", None)
        if self.departure < local_now().replace(second=0, microsecond=0):
            self.issues.append("past")
        self.offers = scheduling.catalogue(self.p, self.stops, self.departure)
        self.categories = len({o["category"] for o in self.offers.values()})
        self.providers = len(
            {
                o["_provider"]
                for o in self.offers.values()
                if o["beneficiary"] == "local"
            }
        )

    @property
    def end(self):
        return self.departure.date() + timedelta(days=self.p["days"] - 1)

    def evaluate(self, entries):
        lines, issues, arrival = scheduling.schedule_items(
            self.p, self.departure, self.offers, self.route, entries
        )
        totals = impact.summary(self.p, lines, self.expenses)
        if totals["remaining"] < 0:
            issues.append("budget")
        if totals["missing"]:
            issues.append("costs")
        plan = dict(
            items=lines,
            summary=totals,
            issues=list(dict.fromkeys(self.issues + issues)),
            **self.route,
            **arrival,
        )
        ranking.score(plan, self.p, self.categories, self.providers)
        return plan

    def response(self):
        return {
            "map": self.map_data,
            "preferences": self.p,
            "expenses": self.expenses,
            "offers": scheduling.options(self.offers),
            "checked_at": now(),
            "demo": current_app.config["APP_ENV"] in ("demo", "testing"),
        }

    def candidates(self):
        interests = set(self.p["interests"] + self.p["required"])
        for key, o in sorted(self.offers.items()):
            if o["category"] == "stay":
                if self.p["accommodation"] != "community":
                    continue
            elif interests and o["interest"] not in interests:
                continue
            for s in o["slots"]:
                quantity = o["default"]
                if o["unit"] == "room_night" and self.p["rooms"]:
                    quantity = self.p["rooms"]
                # Check both ends of an opening window, including a late pickup.
                length = (
                    max(15, o["duration"])
                    if o["category"] == "product"
                    else o["duration"]
                )
                latest = min(1439, s["end"] - length)
                for start in sorted({s["start"], max(s["start"], latest)}):
                    yield {
                        "id": key,
                        "day": s["day"],
                        "start": start,
                        "quantity": quantity,
                        "locked": False,
                    }

    def generate(self, locked):
        p = self.p
        base = self.evaluate(locked)
        if locked and ("locked" in base["issues"] or "budget" in base["issues"]):
            return {
                "plans": [],
                "partial": base,
                "limited": False,
                "reasons": base["issues"],
            }
        pool = [(locked, base)]
        reasons = set(base["issues"]) - {"empty", "night", "interests", "required"}
        candidates = sorted(
            self.candidates(), key=lambda x: (x["day"], x["start"], x["id"])
        )
        limited = len(candidates) > LIMIT

        def preference(pair):
            plan = pair[1]
            return (
                len(plan["issues"]),
                -plan["summary"]["communities"],
                -plan["matches"],
                -plan["scores"][p["mode"]],
                ranking.identity(plan),
            )

        for candidate in candidates[:LIMIT]:
            expanded = []
            for current, _ in pool:
                if len(current) >= 64 or any(
                    i["id"] == candidate["id"] and i["day"] == candidate["day"]
                    for i in current
                ):
                    continue
                entries = current + [candidate]
                plan = self.evaluate(entries)
                hard = set(plan["issues"]) - {
                    "empty",
                    "night",
                    "required",
                    "interests",
                    "deadline",
                    "costs",
                    "occupancy",
                    "routing",
                    "point",
                    "detour",
                }
                if hard:
                    reasons.update(hard)
                    continue
                expanded.append((entries, plan))
            pool.extend(expanded)
            if len(pool) > LIMIT:
                limited = True
                # Preserve diverse prefixes and the unmodified locks for later time slots.
                keep = sorted(pool, key=preference)[:35]
                for mode in ranking.WEIGHTS:
                    keep += sorted(
                        pool,
                        key=lambda pair: (
                            len(pair[1]["issues"]),
                            -pair[1]["summary"]["communities"],
                            -pair[1]["scores"][mode],
                            ranking.identity(pair[1]),
                        ),
                    )[:20]
                keep.append((locked, base))
                pool = list(
                    {
                        ranking.identity(plan): (rows, plan) for rows, plan in keep
                    }.values()
                )
        # Prefer a visit at every selected stop before comparing styles.
        # Never relax a schedule, capacity or budget constraint to do this.
        feasible = [plan for _, plan in pool if not plan["issues"]]
        covered = max((plan["summary"]["communities"] for plan in feasible), default=0)
        plans = ranking.compare(
            [plan for plan in feasible if plan["summary"]["communities"] == covered],
            p["mode"],
        )
        partial = None
        if not plans:
            partial = min(pool, key=lambda pair: (not pair[0], *preference(pair)))[1]
            if partial["issues"] == ["costs"]:
                # Rejected combinations are irrelevant to this usable estimate.
                reasons = {"costs"}
            else:
                reasons.update(partial["issues"])
            if not candidates:
                reasons.add("closed")
        return {
            "plans": plans,
            "partial": partial,
            "limited": limited,
            "reasons": sorted(reasons) if not plans else [],
        }
