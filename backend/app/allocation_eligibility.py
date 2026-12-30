"""Resolve equivalent local offers, available stock and dated resource slots."""

import json

from . import publication as pub
from .availability import day
from .db import one, rows
from .marketplace import details
from .participation import eligible
from .request_validation import points, start_at
from .reservations import load, stock
from .security import now


def slots(rec, x, terms, item, serving=None):
    date = x["date"]
    if one(
        "SELECT 1 FROM availability_exceptions WHERE listing_id=? AND day=?",
        rec["id"],
        date,
    ):
        return
    product = x["category"] == "product"
    length = max(15, item["duration"]) if product else item["duration"]
    lower = x["start"]
    upper = x["end"]
    if product and terms.get("pickup"):
        lower = max(lower, terms["pickup_start"])
        upper = min(upper, terms["pickup_end"])
    if x.get("listing") and length != x["duration"]:
        return
    for slot in rows(
        """SELECT * FROM availability_rules WHERE listing_id=? AND first_day<=? AND last_day>=?
        AND (weekday IS NULL OR weekday=?) ORDER BY start_min,resource_id""",
        rec["id"],
        date,
        date,
        day(date).weekday(),
    ):
        start = max(slot["start_min"], lower)
        if serving is not None:
            if start > serving:
                continue
            start = serving
        end = start + length
        if (
            start >= upper
            or end > slot["end_min"]
            or (end > upper and x["category"] != "stay")
        ):
            continue
        cutoff = (
            start_at(date, start) - item["notice"] * 3600 - item["preparation"] * 60
        )
        if cutoff <= now():
            continue
        yield {
            "resource_id": None if product else slot["resource_id"],
            "start": start,
            "end": end,
            "start_at": start_at(date, start),
            "end_at": start_at(date, end),
            "cutoff": cutoff,
            "capacity": min(slot["capacity"], item["capacity"]),
        }


def candidates(p, x, terms, declined, planned, serving=None):
    cid = p["community_id"]
    spec = x["specification"]
    rejected = []
    choices = []
    if not spec:
        return [], [{"name": x["title"], "reason": "unmatched"}]
    for link in rows(
        """SELECT l.*,e.position,e.last_turn,x.public_id listing,x.provider_id,p.public_id provider,
        p.display_name name,p.owner_user_id,s.attributes FROM listing_specifications l
        JOIN publication_permissions x ON x.id=l.listing_id JOIN providers p ON p.id=x.provider_id
        JOIN offering_specifications s ON s.id=l.specification
        JOIN rotation_entries e ON e.specification=l.specification AND e.provider_id=p.id
        WHERE s.state='approved' AND x.community_id=? AND l.community_id=? AND l.specification=?
        ORDER BY e.last_turn,e.position,p.public_id,x.public_id""",
        cid,
        cid,
        spec,
    ):
        rec = pub.gate(link["listing"])
        item = details(rec)
        why = ineligible(rec, item, link, x, terms, declined)
        if why:
            rejected.append({"name": link["name"], "reason": why})
            continue
        cat = item["category"]
        product = cat == "product"
        if x["unit"] in ("group", "session") and x["quantity"] != 1:
            rejected.append({"name": link["name"], "reason": "specification"})
            continue
        exclusive = cat in ("guide", "culture", "farm", "workshop") or item["unit"] in (
            "group",
            "session",
        )
        split = (
            product
            or (cat == "meal" and not exclusive)
            or (cat == "stay" and terms.get("split_stay"))
        )
        base = {
            "name": link["name"],
            "provider": link["provider"],
            "provider_id": link["provider_id"],
            "listing": link["listing"],
            "listing_id": rec["id"],
            "listing_version": rec["version"],
            "specification": spec,
            "position": x["position"],
            "exclusive": bool(exclusive),
            "turn": link["last_turn"],
            "rank": link["position"],
            "increment": link["increment"],
            "minimum": max(item["minimum"], link["minimum"]),
            "split": bool(split),
            "occupancy": (item.get("occupancy") or 1)
            if item["unit"] == "room_night"
            else 1,
            "price": item["price"],
            "unit": item["unit"],
            "owner": link["owner_user_id"],
            "reason": "named"
            if x.get("listing") == link["listing"]
            else "first"
            if link["last_turn"] is None
            else "rotation",
        }
        viable = False
        for slot in slots(rec, x, terms, item, serving):
            if product:
                available = (
                    item["quantity"]
                    - stock(rec["id"])
                    - sum(
                        y["quantity"] for y in planned if y["listing_id"] == rec["id"]
                    )
                )
            else:
                occupied = load(
                    slot["resource_id"], slot["start_at"], slot["end_at"], planned
                )
                available = slot["capacity"] - occupied
                if available <= 0 or (exclusive and occupied):
                    continue
                if cat == "stay" and item["unit"] == "room_night":
                    if not item["occupancy"] or terms["guests"] < item["minimum"]:
                        continue
                    rooms = pub.data_for(rec)["rooms"]
                    available = min(
                        rooms - occupied // item["occupancy"],
                        available // item["occupancy"],
                    )
                    if (
                        not split
                        and x["quantity"] * item["occupancy"] < terms["guests"]
                    ):
                        continue
                elif not split:
                    if available < terms["guests"] or terms["guests"] < item["minimum"]:
                        continue
                    if exclusive:
                        available = x["quantity"]
            if available >= base["minimum"] or (
                exclusive and available >= x["quantity"]
            ):
                choices.append(
                    base
                    | slot
                    | {
                        "available": available,
                        "minimum": x["quantity"] if exclusive else base["minimum"],
                    }
                )
                viable = True
        if not viable:
            rejected.append(
                {"name": link["name"], "reason": "stock" if product else "capacity"}
            )
    return choices, rejected


def ineligible(rec, item, link, x, terms, declined):
    if not pub.visible(rec) or item["beneficiary"] != "local":
        return "permission"
    if (x["position"], link["provider_id"]) in declined:
        return "declined"
    if not eligible(link["provider_id"], x["date"]):
        return "paused"
    if item["category"] != x["category"] or item["unit"] != x["unit"]:
        return "specification"
    if x.get("listing") == link["listing"] and x.get("version") != rec["version"]:
        return "specification"
    if (
        link["revision"]
        != one(
            "SELECT max(version) v FROM listing_revisions WHERE listing_id=?", rec["id"]
        )["v"]
    ):
        return "specification"
    if (
        x.get("listing")
        and x["listing"] != link["listing"]
        and x.get("substitution") not in ("provider", "similar", "revised")
    ):
        return "named"
    if x["price"] != item["price"]:
        return "price"
    if x["category"] == "product":
        pickup = link["pickup"]
        if pickup not in points(rec["community_id"]) or (
            terms.get("pickup") and pickup != terms["pickup"]
        ):
            return "pickup"
        if x.get("place") and item["point"] != x["place"]:
            return "pickup"
    if x["category"] == "meal" and terms.get("diet"):
        attrs = json.loads(link["attributes"])
        if terms["diet"].casefold() not in (
            attrs.get("diet", "").casefold(),
            item["dietary"].casefold(),
        ):
            return "diet"
    return None
