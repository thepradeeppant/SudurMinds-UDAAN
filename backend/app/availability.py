"""Bounded local-calendar rules. An overnight slot belongs to its starting day."""

import itertools
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from flask import abort

from .db import execute, one, rows
from .publication import clean, number
from .security import now

KTM = ZoneInfo("Asia/Kathmandu")
DAY = timedelta(days=1)


def day(value):
    try:
        d = date.fromisoformat(value)
        if d.isoformat() == value and 1 < d.year < 9999:
            return d
    except (TypeError, ValueError):
        pass
    abort(400)


def local_now():
    return datetime.fromtimestamp(now(), KTM)


def schedule(rec):
    return {
        "slots": rows(
            """SELECT r.name resource,a.first_day,a.last_day,a.weekday,a.start_min,a.end_min,a.capacity
        FROM availability_rules a JOIN service_resources r ON r.id=a.resource_id WHERE listing_id=? ORDER BY first_day,start_min""",
            rec["id"],
        ),
        "blackouts": [
            x["day"]
            for x in rows(
                "SELECT day FROM availability_exceptions WHERE listing_id=?", rec["id"]
            )
        ],
    }


def occurrences(slot, blocked):
    d = day(slot["first_day"])
    end = day(slot["last_day"])
    weekly = slot["weekday"] is not None
    if weekly:
        d += timedelta(days=(slot["weekday"] - d.weekday()) % 7)
    while d <= end:
        if d.isoformat() not in blocked:
            yield d
        d += timedelta(days=7 if weekly else 1)


def intervals(slot, blocked):
    for d in occurrences(slot, blocked):
        base = d.toordinal() * 1440
        yield base + slot["start_min"], base + slot["end_min"]


def check_calendar(rec):
    """Recheck previously inactive schedules when they return for publication."""
    for resource in rows(
        "SELECT DISTINCT resource_id FROM availability_rules WHERE listing_id=?",
        rec["id"],
    ):
        timeline = []
        for rule in rows(
            """SELECT a.* FROM availability_rules a JOIN publication_permissions x ON x.id=a.listing_id
            WHERE resource_id=? AND (a.listing_id=? OR x.state NOT IN ('withdrawn','unpublished','suspended'))""",
            resource["resource_id"],
            rec["id"],
        ):
            blocked = {
                r["day"]
                for r in rows(
                    "SELECT day FROM availability_exceptions WHERE listing_id=?",
                    rule["listing_id"],
                )
            }
            timeline.extend(intervals(rule, blocked))
        if any(b[0] < a[1] for a, b in itertools.pairwise(sorted(timeline))):
            abort(409)


def calendar(rec, offer, slots, blackouts, actor):
    if (
        not isinstance(slots, list)
        or not isinstance(blackouts, list)
        or len(slots) > 100
        or len(blackouts) > 366
    ):
        abort(400)
    key = rec["id"]
    execute("DELETE FROM availability_rules WHERE listing_id=?", key)
    execute("DELETE FROM availability_exceptions WHERE listing_id=?", key)
    for value in blackouts:
        execute(
            "INSERT INTO availability_exceptions VALUES(?,?)",
            key,
            day(value).isoformat(),
        )
    for s in slots:
        if not isinstance(s, dict) or s.keys() != {
            "resource",
            "first_day",
            "last_day",
            "weekday",
            "start_min",
            "end_min",
            "capacity",
        }:
            abort(400)
        first, last = day(s["first_day"]), day(s["last_day"])
        if not 0 <= (last - first).days <= 366:
            abort(400)
        if s["weekday"] is None:
            if first != last:
                abort(400)
        else:
            number(s["weekday"], 0, 6)
        start = number(s["start_min"], 0, 1439)
        end = number(s["end_min"], start + max(1, offer["duration"]), start + 1440)
        cap = number(s["capacity"], offer["minimum"], offer["capacity"])
        name = clean(s["resource"], 60, True).casefold()
        execute(
            "INSERT OR IGNORE INTO service_resources(provider_id,name) VALUES(?,?)",
            rec["provider_id"],
            name,
        )
        resource = one(
            "SELECT id FROM service_resources WHERE provider_id=? AND name=?",
            rec["provider_id"],
            name,
        )["id"]
        if not list(occurrences(s, set())):
            abort(400)
        execute(
            """INSERT INTO availability_rules(listing_id,resource_id,first_day,last_day,weekday,start_min,end_min,capacity,editor)
          VALUES(?,?,?,?,?,?,?,?,?)""",
            key,
            resource,
            s["first_day"],
            s["last_day"],
            s["weekday"],
            start,
            end,
            cap,
            actor,
        )
    check_calendar(rec)


def remaining(rec,offer,slot,date):
    from .reservations import load
    resource=one("SELECT id FROM service_resources WHERE name=? AND provider_id=?",slot["resource"],rec["provider_id"])
    start=int(datetime.combine(date,datetime.min.time(),KTM).timestamp())
    used=load(resource["id"],start+60*slot["start_min"],start+60*slot["end_min"])
    return max(0,slot["capacity"]-used)


def public_schedule(rec, offer, wanted=None, group=1, after=None):
    plan = schedule(rec)
    future = local_now() + timedelta(
        hours=offer["notice"], minutes=offer["preparation"]
    )
    choices = []
    for slot in plan["slots"]:
        if slot["capacity"] < group and offer["category"] != "product":
            continue
        for d in occurrences(slot, set(plan["blackouts"])):
            if wanted and d != wanted:
                continue
            start = datetime.combine(d, datetime.min.time(), KTM) + timedelta(
                minutes=slot["start_min"]
            )
            end = start + timedelta(minutes=slot["end_min"] - slot["start_min"])
            if start >= future and (
                after is None
                or start >= after
                or (offer["category"] == "product" and end > after)
            ):
                choices.append((start, end, slot))
    choices.sort(key=lambda x: x[0])
    times=[]
    # Check reserved capacity in chronological order only until the page is full.
    for start,end,slot in choices:
        capacity=slot["capacity"] if offer["category"]=="product" else remaining(rec,offer,slot,start.date())
        if offer["category"]!="product" and capacity<max(group,offer["minimum"]):
            continue
        times.append({"start":start.isoformat(),"end":end.isoformat(),"capacity":capacity})
        if len(times)==12:
            break
    stock = offer.get("quantity", 1) >= {"kg": 1000, "100g": 100}.get(offer["unit"], 1)
    return {"available": bool(times and stock), "times": times}
