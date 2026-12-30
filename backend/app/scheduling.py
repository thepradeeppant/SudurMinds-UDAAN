"""Build a per-request public catalogue and validate every chronological movement."""

from datetime import datetime, timedelta

from . import pricing, routing
from . import publication as pub
from .availability import KTM, local_now, schedule
from .db import one
from .discovery import offerings, places
from .marketplace import details
from .meeting_points import arrivals


def journey(p):
    empty = {
        "drive": None,
        "extra": None,
        "largest": None,
        "legs": [],
        "source": "unavailable",
    }
    points = []
    stops = []
    problems = []
    for key in p["selected"]:
        row = one("SELECT community_id FROM meeting_points WHERE public_id=?", key)
        cid = row and row["community_id"]
        profile = pub.profile("community", cid) if cid else None
        point = (
            next(
                (x for x in arrivals(cid, p["transport"]) if x["public_id"] == key),
                None,
            )
            if cid
            else None
        )
        if not point or not pub.visible(profile) or any(x["cid"] == cid for x in stops):
            problems.append("point")
            continue
        fields = pub.public_fields(profile)
        points.append(point)
        stops.append(
            {"cid": cid, "stop": key, "community": fields["title"],
             "profile": {k: fields.get(k) for k in ("language", "title", "alt_title")}}
        )
    directory = {x["public_id"]: x for x in places()}
    a, b = directory.get(p["origin"]), directory.get(p["destination"])
    if problems or not a or not b or routing.mode() == "browse":
        return stops, empty, problems or ["routing"]
    try:
        base = routing.road([a, b])["seconds"]
        direct = [routing.road([a, x, b]) for x in points]
        route = direct[0] if len(points) == 1 else routing.road([a, *points, b])
        individual = [routing.extra(base, x["seconds"]) for x in direct]
        extra = routing.extra(base, route["seconds"])
        if not routing.within(p["limit"], individual, extra, p["scope"]):
            problems.append("detour")
        # Expose only approved route anchors. Do not include contacts, internal
        # community IDs, private addresses or verification evidence.
        anchors = [
            {k: point[k] for k in ("name_en", "name_ne", "latitude", "longitude")}
            for point in [a, *points, b]
        ]
        for anchor, stop in zip(anchors[1:-1], stops, strict=True):
            anchor.update(stop=stop["stop"], profile=stop["profile"])
        source = (
            route.get("source", "controlled")
            if routing.mode() == "demo"
            else "openrouteservice"
        )
        return (
            stops,
            {
                "map": {
                    "anchors": anchors,
                    "geometry": route["geometry"],
                    "boundaries": list(range(len(anchors)))
                    if source == "controlled" else route.get("boundaries"),
                },
                "drive": routing.seconds(route["seconds"]),
                "extra": routing.seconds(extra),
                "largest": routing.seconds(max(individual)),
                "legs": [(routing.seconds(x) + 59) // 60 for x in route["legs"]],
                "source": source,
            },
            problems,
        )
    except routing.RouteError:
        return stops, empty, ["routing"]


def catalogue(p, stops, departure):
    result = {}
    today = local_now()
    for index, stop in enumerate(stops):
        for rec in offerings(stop["cid"]):
            if not pub.visible(rec):
                continue
            detail = details(rec,available=True)
            content = pub.data_for(rec)
            flags = []
            guests = p["travellers"]
            product = detail["category"] == "product"
            if not product and not detail["minimum"] <= guests <= detail["capacity"]:
                flags.append("capacity")
            if any(content.get(k) != "yes" for k in p["access"]):
                flags.append("access")
            preferences = [content.get(k) == "yes" for k in p["prefer_access"]]
            if detail["category"] == "meal" and p["diet"]:
                matches = p["diet"].casefold() in {
                    x.strip().casefold() for x in detail["dietary"].split(",")
                }
                if p["diet_required"] and not matches:
                    flags.append("diet")
                elif not p["diet_required"]:
                    preferences.append(matches)
            ready = today + timedelta(
                hours=detail["notice"], minutes=detail["preparation"]
            )
            calendar = schedule(rec)
            slots = []
            for n in range(p["days"]):
                date = departure.date() + timedelta(days=n)
                day = date.isoformat()
                if day in calendar["blackouts"]:
                    continue
                for slot in calendar["slots"]:
                    if not slot["first_day"] <= day <= slot["last_day"] or slot[
                        "weekday"
                    ] not in (None, date.weekday()):
                        continue
                    start = slot["start_min"]
                    open_at = datetime.combine(
                        date, datetime.min.time(), KTM
                    ) + timedelta(minutes=start)
                    reason = None
                    from .availability import remaining
                    if not product and remaining(rec,detail,slot,date) < guests:
                        reason = "capacity"
                    if open_at < ready:
                        reason = "notice"
                    slots.append(
                        {
                            "day": n + 1,
                            "start": start,
                            "end": slot["end_min"],
                            "reason": reason,
                        }
                    )
            key = rec["public_id"]
            result[key] = dict(
                id=key,
                version=rec["version"],
                _provider=rec["provider_id"],
                _listing=rec["id"],
                title=content["title"],
                alt_title=content.get("alt_title"),
                language=content["language"],
                stop=stop["stop"],
                community=stop["community"],
                index=index,
                rooms=content.get("rooms"),
                beds=content.get("beds"),
                slots=slots,
                flags=flags,
                default=pricing.units(detail, guests),
                preferences=preferences,
                includes=content.get("includes", ""),
                excludes=content.get("excludes", ""),
                **detail,
            )
    return result


def options(offers):
    return [
        {k: v for k, v in o.items() if not k.startswith("_")} for o in offers.values()
    ]


def schedule_items(p, departure, offers, route, inputs):
    problems = []
    result = []
    overnight = set()
    stock = {}
    legs = route["legs"]
    cursor = departure.hour * 60 + departure.minute
    lower, upper = p["window_start"], p["window_end"]
    if not lower <= cursor < upper:
        problems.append("window")
    previous = -1
    for item in sorted(inputs, key=lambda x: (x["day"], x["start"], x["id"])):
        offer = offers.get(item["id"])
        if not offer:
            problems.append("unavailable")
            if item["locked"]:
                problems.append("locked")
            continue
        flags = offer["flags"].copy()
        idx = offer["index"]
        day, start = item["day"], item["start"]
        offset = (day - 1) * 1440
        when = offset + start
        cat = offer["category"]
        stay = cat == "stay"
        product = cat == "product"
        duration = max(15, offer["duration"]) if product else offer["duration"]
        slots = [
            s
            for s in offer["slots"]
            if s["day"] == day and s["start"] <= start and start + duration <= s["end"]
        ]
        if not slots:
            flags.append("closed")
        elif all(s["reason"] for s in slots):
            flags.append(slots[0]["reason"])
        q = item["quantity"]
        if product:
            stock[item["id"]] = stock.get(item["id"], 0) + q
            if stock[item["id"]] > offer["quantity"]:
                flags.append("stock")
        elif offer["unit"] == "room_night":
            if not offer["occupancy"]:
                flags.append("occupancy")
            if (
                not offer["rooms"]
                or not offer["beds"]
                or q < offer["default"]
                or q > offer["rooms"]
                or p["travellers"] > offer["beds"]
            ):
                flags.append("rooms")
        elif q != offer["default"]:
            flags.append("quantity")
        if idx < previous:
            flags.append("order")
        travel = sum(legs[previous + 1 : idx + 1])
        buffer = 30 if stay else (15 if previous != idx else 10)
        if cursor < offset:
            cursor = offset + lower
        earliest = cursor + travel + buffer
        if earliest > when:
            flags.append("overlap" if cursor > when else "arrival")
        if start < lower or start >= upper:
            flags.append("window")
        end = when + duration
        if stay:
            if (
                day >= p["days"]
                or day in overnight
                or end < offset + 1440
                or p["accommodation"] != "community"
            ):
                flags.append("night")
            overnight.add(day)
            end = max(end, offset + 1440 + lower) + 30
            if end > offset + 1440 + upper:
                flags.append("window")
        elif start + duration > upper:
            flags.append("window")
        previous = idx
        cursor = end
        if flags and item["locked"]:
            flags.append("locked")
        problems.extend(flags)
        line = {
            k: offer[k]
            for k in (
                "_provider",
                "title",
                "alt_title",
                "language",
                "category",
                "price",
                "unit",
                "version",
                "beneficiary",
                "stop",
                "community",
                "interest",
                "preferences",
                "includes",
                "excludes",
            )
        }
        result.append(
            line
            | item
            | {
                "duration": duration,
                "travel": travel if legs else None,
                "buffer": buffer,
                "wait": max(0, when - earliest) if legs else None,
                "end": end - offset,
                "issues": flags,
                "cost": pricing.cost(offer, q),
            }
        )
    if p["accommodation"] == "community" and len(overnight) != p["days"] - 1:
        problems.append("night")
    if not result or (
        all(x["category"] == "stay" for x in result)
        and "stay" not in p["interests"] + p["required"]
    ):
        problems.append("empty")
    if not set(p["required"]) <= {x["interest"] for x in result}:
        problems.append("required")
    if p["interests"] and not set(p["interests"]) & {x["interest"] for x in result}:
        problems.append("interests")
    last = (p["days"] - 1) * 1440
    if cursor < last:
        cursor = last + lower
    final = sum(legs[previous + 1 :])
    if cursor + final > last + min(upper, p["latest"]):
        problems.append("deadline")
    return (
        result,
        problems,
        {
            "final_leg": final if legs else None,
            "arrival": cursor + final - last if legs else None,
        },
    )
