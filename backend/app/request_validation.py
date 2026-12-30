"""Build reviewable public terms from trusted listings or unassigned group demand."""

import re
from datetime import datetime, timedelta

from flask import abort, g

from . import demo_bookings, itineraries, pricing
from . import publication as pub
from .availability import KTM, day, schedule
from .db import rows
from .marketplace import UNITS, details
from .meeting_points import arrivals
from .notifications import recipients
from .planner import member, strings
from .publication import clean, number
from .security import now

ALTERNATIVES = ("similar", "provider", "time", "revised")


def allowed(data, *names):
    if not isinstance(data, dict) or data.keys() - set(names):
        abort(400)


def flag(data, key):
    value = data.get(key, False)
    if type(value) != bool:
        abort(400)
    return value


def points(cid):
    found = {}
    for mode in ("car", "taxi"):
        for p in arrivals(cid, mode):
            found[p["public_id"]] = p["name_en"] + " · " + p["name_ne"]
    return found


def options():
    result = []
    sample = None
    for x in rows(
        "SELECT * FROM publication_permissions WHERE kind='community' ORDER BY id"
    ):
        if pub.visible(x):
            cid = x["community_id"]
            places = points(cid)
            result.append(
                {
                    "id": x["public_id"],
                    "title": pub.data_for(x)["title"],
                    "points": places,
                    "ready": bool(set(recipients(cid))-{g.user["id"]}),
                }
            )
            if places and demo_bookings.enabled(cid):
                sample = demo_bookings.sample(x["public_id"], next(iter(places)))
    return {"communities": result, "units": UNITS, "sample": sample}


def start_at(date, minute):
    return int(
        (
            datetime.combine(day(date), datetime.min.time(), KTM)
            + timedelta(minutes=minute)
        ).timestamp()
    )


def window(data, prefix=""):
    start = number(data.get(prefix + "start"), 0, 1439)
    return start, number(data.get(prefix + "end"), start + 1, 1440)


def common(data):
    phone = clean(data.get("phone", ""), 20)
    if flag(data,"share_phone")!=bool(phone) or (phone and not re.fullmatch(r"(?:9[0-9]{9}|\+[1-9][0-9]{7,14})",phone)):
        abort(400)
    return dict(
        phone=phone,
        partial=flag(data, "partial"),
        alternatives=strings(data.get("alternatives", []), ALTERNATIVES),
        **{k: clean(data.get(k, ""), 400) for k in ("diet", "access", "instructions")},
    )


def group(data):
    allowed(
        data,
        "kind",
        "community",
        "guests",
        "start",
        "end",
        "date",
        "group_name",
        "group_type",
        "split_stay",
        "items",
        "pickup",
        "pickup_start",
        "pickup_end",
        "budget",
        "basis",
        "phone",
        "share_phone",
        "partial",
        "alternatives",
        "diet",
        "access",
        "instructions",
    )
    rec = pub.gate(clean(data.get("community"), 80, True))
    if rec["kind"] != "community" or not pub.visible(rec):
        abort(409)
    cid = rec["community_id"]
    start, end = window(data)
    guests = number(data.get("guests"), 1, 50)
    date = day(clean(data.get("date"),10,True)).isoformat()
    if start_at(date, start) <= now():
        abort(409)
    basis = member(data.get("basis"), ("person", "group"))
    budget = number(data.get("budget")) * (guests if basis == "person" else 1)
    terms = dict(
        common(data),
        split_stay=flag(data,"split_stay"),
        guests=guests,
        date=date,
        start=start,
        end=end,
        group_type=member(
            data.get("group_type", ""),
            ("", "family", "friends", "education", "office", "tour", "community"),
        ),
        group_name=clean(data.get("group_name", ""), 80),
    )
    items = data.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 32:
        abort(400)
    lines = []
    demo = demo_bookings.enabled(cid)
    for x in items:
        allowed(x, "category", "title", "unit", "quantity")
        cat = member(x.get("category"), UNITS)
        unit = member(x.get("unit"), UNITS[cat])
        title = clean(x.get("title"), 100, True)
        q = number(x.get("quantity"), 1, 1000000)
        price = next(
            (
                p
                for n, c, u, p in demo_bookings.PRICES
                if demo and (title, cat, unit) == (n, c, u)
            ),
            None,
        )
        line = {
            "title": title,
            "category": cat,
            "unit": unit,
            "quantity": q,
            "price": price,
            "date": date,
            "start": start,
            "end": end,
        }
        lines.append(
            line | {"cost": pricing.cost(line, q) if price is not None else None}
        )
    if any(x["category"] == "product" for x in lines):
        point = clean(data.get("pickup"), 80, True)
        a, b = window(data, "pickup_")
        place = points(cid).get(point)
        if not place or not start <= a < b <= end:
            abort(409)
        terms.update(pickup=point, place=place, pickup_start=a, pickup_end=b)
    return budget, None, [], [part(rec, terms, lines)]


def part(rec, terms, items):
    return {
        "community": pub.data_for(rec)["title"],
        "community_key": rec["public_id"],
        "terms": terms,
        "items": items,
        "ready": bool(set(recipients(rec["community_id"])) - {g.user["id"]}),
    }


def saved(data):
    allowed(data, "kind", "itinerary", "version", "preferences", "exclude")
    row = itineraries.owned(clean(data.get("itinerary"), 80, True))
    if row["version"] != number(data.get("version"), 1):
        abort(409)
    trip = itineraries.read(row)
    if trip["changed"] or trip["plan"]["issues"] or trip["missing_count"]:
        abort(409)
    prefs = data.get("preferences", {})
    if not isinstance(prefs, dict):
        abort(400)
    omit = strings(data.get("exclude", []))
    for pref in prefs.values():
        allowed(pref,"phone","share_phone","partial","alternatives","diet","access","instructions")
        common(pref)
    parts = {}
    excluded = [{"title": k, "cost": v} for k, v in trip["expenses"].items() if v]
    stock = {}
    for x in trip["plan"]["items"]:
        if x["beneficiary"] == "unknown":
            abort(409)
        rec = pub.gate(x["id"])
        profile = pub.profile("community", rec["community_id"])
        key = profile["public_id"]
        if x["beneficiary"] == "external" or key in omit:
            excluded.append({"title": x["title"], "cost": x["cost"]})
            continue
        if key not in parts:
            pref = prefs.get(key, {})
            parts[key] = part(
                profile, dict(common(pref), guests=trip["travellers"]), []
            )
        line = {
            k: x[k]
            for k in (
                "title",
                "category",
                "unit",
                "quantity",
                "price",
                "cost",
                "start",
                "duration",
                "includes",
                "excludes",
                "version",
            )
        }
        date = day(row["start_day"]) + timedelta(days=x["day"] - 1)
        line.update(
            listing=x["id"],
            date=date.isoformat(),
            end=x["start"] + x["duration"],
            provider=pub.profile("provider", rec["provider_id"])["public_id"],
            rules=pub.data_for(rec).get("rules", ""),
        )
        if line["category"] == "product":
            detail = details(rec)
            line.update(
                place=detail["point"], pickup_instructions=detail["instructions"]
            )
        check_line(line, rec["community_id"], trip["travellers"], stock)
        parts[key]["items"].append(line)
    if not 1 <= len(parts) <= 3:
        abort(409)
    if prefs.keys()-parts.keys()-set(omit):
        abort(400)
    return trip["budget"], row["id"], excluded, list(parts.values())


def check_line(line, cid, guests, stock):
    cutoff = start_at(line["date"], line["start"])
    if "listing" not in line:
        if cutoff <= now():
            abort(409)
        return cutoff
    rec = pub.gate(line["listing"])
    if (
        rec["community_id"] != cid
        or not pub.visible(rec)
        or rec["version"] != line["version"]
    ):
        abort(409)
    detail = details(rec,available=True)
    q = line["quantity"]
    if (
        detail["price"] != line["price"]
        or detail["beneficiary"] != "local"
        or detail["unit"] != line["unit"]
    ):
        abort(409)
    product = detail["category"] == "product"
    if product:
        stock[rec["id"]] = stock.get(rec["id"], 0) + q
        if (
            stock[rec["id"]] > detail["quantity"]
            or detail["point"] != line["place"]
            or detail["instructions"] != line["pickup_instructions"]
        ):
            abort(409)
    elif not detail["minimum"] <= guests <= detail["capacity"]:
        abort(409)
    elif line["unit"]=="room_night":
        content=pub.data_for(rec)
        if not detail["occupancy"] or q<pricing.units(detail,guests) or q>content["rooms"] or guests>content["beds"]:
            abort(409)
    elif q!=pricing.units(detail,guests):
        abort(409)
    cutoff -= 3600 * detail["notice"] + 60 * detail["preparation"]
    calendar = schedule(rec)
    date = line["date"]
    from .availability import remaining
    if (
        cutoff <= now()
        or date in calendar["blackouts"]
        or not any(
            slot["first_day"] <= date <= slot["last_day"]
            and slot["weekday"] in (None, day(date).weekday())
            and slot["start_min"] <= line["start"]
            and line["end"] <= slot["end_min"]
            and (product or remaining(rec,detail,slot,day(date)) >= guests)
            for slot in calendar["slots"]
        )
    ):
        abort(409)
    return cutoff


def revalidate(p, terms, items):
    cid = p["community_id"]
    if not pub.visible(pub.profile("community", cid)) or not (set(recipients(cid))-{p["owner_id"]}):
        abort(409)
    if "pickup" in terms and points(cid).get(terms["pickup"]) != terms["place"]:
        abort(409)
    stock = {}
    return min(check_line(x, cid, terms["guests"], stock) for x in items)
