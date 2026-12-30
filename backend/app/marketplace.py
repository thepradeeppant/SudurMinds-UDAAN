"""Category-specific offer validation shared by interactive entry and CSV."""

import json

from flask import abort

from . import publication as pub
from .db import execute, one

ACTIVITIES = ("person", "group", "session")
INTERESTS = {
    "meal": "food",
    "guide": "nature",
    "workshop": "workshop",
    "farm": "farm",
    "product": "shopping",
    "culture": "culture",
    "stay": "stay",
}
TAGS = (*INTERESTS.values(), "craft")
UNITS = {
    "meal": ("person", "meal", "group"),
    "stay": ("room_night", "person_night"),
    "guide": ("hour", "half_day", "day", "group"),
    "culture": ACTIVITIES,
    "farm": ACTIVITIES,
    "workshop": ACTIVITIES,
    "product": ("piece", "pack", "set", "100g", "kg"),
}
COLUMNS = (
    "category",
    "price",
    "free",
    "unit",
    "minimum",
    "capacity",
    "duration",
    "notice",
    "preparation",
)
INFO = {
    "diet",
    "allergens",
    "children",
    "difficulty",
    "photography",
    "etiquette",
    "clothing",
    "includes",
    "excludes",
}


def validate(data):
    if not isinstance(data, dict) or data.keys() - set(COLUMNS) - {
        "content",
        "point",
        "instructions",
        "rooms",
        "beds",
        "occupancy",
        "beneficiary",
        "interest",
        "dietary",
    }:
        abort(400)
    cat = pub.clean(data.get("category"))
    if cat not in UNITS or data.get("unit") not in UNITS[cat]:
        abort(400)
    result = {
        "category": cat,
        "unit": data["unit"],
        "price": pub.number(data.get("price")),
        "free": data.get("free"),
    }
    if type(result["free"]) != bool or result["free"] != (result["price"] == 0):
        abort(400)
    product = cat == "product"
    result.update(
        notice=pub.number(data.get("notice", 0), 0, 8760),
        preparation=pub.number(data.get("preparation", 0), 0, 525600),
        minimum=pub.number(data.get("minimum", 1), 1, 100000),
        capacity=pub.number(data.get("capacity", 1), 1, 100000),
        duration=pub.number(data.get("duration", 0), 0 if product else 1, 1440),
    )
    if result["minimum"] > result["capacity"]:
        abort(400)
    result["content"] = pub.content(data.get("content"), INFO)
    result["beneficiary"] = data.get("beneficiary", "local")
    result["interest"] = data.get("interest", INTERESTS[cat])
    result["dietary"] = pub.clean(data.get("dietary", ""), 80) if cat == "meal" else ""
    if (
        result["beneficiary"] not in ("local", "external", "unknown")
        or result["interest"] not in TAGS
    ):
        abort(400)
    if product:
        for key in ("point", "instructions"):
            result[key] = pub.clean(data.get(key), 160, True)
    if cat == "stay":
        rooms = pub.number(data.get("rooms"), 1, 10000)
        beds = pub.number(data.get("beds"), rooms, 100000)
        if result["capacity"] > beds:
            abort(400)
        result["content"].update(rooms=rooms, beds=beds)
        if data.get("occupancy") is not None:
            result["occupancy"] = pub.number(data["occupancy"], 1, beds)
    return result


def save(p, offer, auth, rec=None, version=None):
    values = [offer[k] for k in COLUMNS] + [json.dumps(offer["content"])]
    if rec:
        old = one("SELECT category,unit FROM listings WHERE id=?", rec["id"])
        if old["category"] != offer["category"] or (
            old["category"] == "product" and old["unit"] != offer["unit"]
        ):
            abort(409)
        if one(
            "SELECT 1 FROM availability_rules WHERE listing_id=? AND (capacity>? OR capacity<? OR end_min-start_min<?)",
            rec["id"],
            offer["capacity"],
            offer["minimum"],
            offer["duration"],
        ):
            abort(409)
        rec = pub.revise(rec, version)
        execute(
            "UPDATE listings SET "
            + ",".join(k + "=?" for k in (*COLUMNS, "content"))
            + " WHERE id=?",
            *values,
            rec["id"],
        )
    else:
        rec = pub.create("listing", p["community_id"], p["id"])
        execute(
            "INSERT INTO listings VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            rec["id"],
            p["id"],
            *values,
        )
        if offer["category"] == "product":
            execute(
                "INSERT INTO inventory VALUES(?,0,?)",
                rec["id"],
                "g" if offer["unit"] in ("kg", "100g") else "count",
            )
    execute(
        """INSERT INTO listing_planning_details(listing_id,occupancy,beneficiary,interest,dietary)
      VALUES(?,?,?,?,?) ON CONFLICT(listing_id) DO UPDATE SET occupancy=excluded.occupancy,
      beneficiary=excluded.beneficiary,interest=excluded.interest,dietary=excluded.dietary""",
        rec["id"],
        offer.get("occupancy"),
        offer.get("beneficiary", "local"),
        offer.get("interest", INTERESTS[offer["category"]]),
        offer.get("dietary", ""),
    )
    if offer["category"] == "product":
        execute(
            "INSERT OR REPLACE INTO pickup_points VALUES(?,?,?)",
            rec["id"],
            offer["point"],
            offer["instructions"],
        )
    execute(
        "INSERT INTO listing_revisions(listing_id,version,editor,snapshot) VALUES(?,?,?,?)",
        rec["id"],
        rec["version"],
        rec["editor"],
        json.dumps(offer),
    )
    pub.log(rec, "listing.draft", auth)
    return rec


def details(rec,available=False):
    if rec["kind"] != "listing":
        abort(404)
    data = one("SELECT " + ",".join(COLUMNS) + " FROM listings WHERE id=?", rec["id"])
    data["free"] = bool(data["free"])
    data.update(
        one(
            "SELECT occupancy,beneficiary,interest,dietary FROM listing_planning_details WHERE listing_id=?",
            rec["id"],
        )
        or {
            "occupancy": None,
            "beneficiary": "local",
            "interest": INTERESTS[data["category"]],
            "dietary": "",
        }
    )
    data.update(
        one(
            "SELECT point,instructions FROM pickup_points WHERE listing_id=?", rec["id"]
        )
        or {}
    )
    data.update(
        one("SELECT quantity,measure FROM inventory WHERE listing_id=?", rec["id"])
        or {}
    )
    if available and "quantity" in data:
        from .reservations import stock
        data["quantity"]=max(0,data["quantity"]-stock(rec["id"]))
    return data
