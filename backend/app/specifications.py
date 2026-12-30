import json

from flask import abort, g

from . import publication as pub
from .allocation_validation import get, independent, reviewed, version
from .audit import audit
from .db import execute, one, rows, uid
from .marketplace import UNITS, details
from .permissions import coordinator
from .request_validation import points
from .validation import choice, fields, text

ATTRS = (
    "material",
    "size",
    "variant",
    "quality",
    "requirements",
    "menu",
    "diet",
    "allergens",
    "location",
)


def specifications(cid):
    data = rows(
        "SELECT * FROM offering_specifications WHERE community_id=? ORDER BY name", cid
    )
    for s in data:
        s["attributes"] = json.loads(s["attributes"])
        s["independent"] = s.pop("author") != g.user["id"]
        s.pop("reviewer")
        s.pop("community_id")
    return data


def save(cid, key=None):
    fields("name", "category", "unit", "version", "pickup", *ATTRS)
    coordinator(cid)
    name = text("name")
    cat = choice("category", UNITS)
    unit = choice("unit", UNITS[cat])
    attrs = {k: pub.clean(g.data.get(k, ""), 160) for k in ATTRS}
    attrs["pickup"] = pub.clean(g.data.get("pickup", ""))
    if cat == "product" and (
        attrs["pickup"] not in points(cid) or not attrs["quality"]
    ):
        abort(400)
    if cat == "meal" and not all(
        attrs[k] for k in ("location", "menu", "allergens", "diet")
    ):
        abort(400)
    args = (name, cat, unit, json.dumps(attrs), g.user["id"])
    if key:
        spec = get("offering_specifications", key)
        version(spec)
        if spec["state"] == "approved" or spec["community_id"] != cid:
            abort(409)
        execute(
            """UPDATE offering_specifications SET name=?,category=?,unit=?,attributes=?,author=?,version=version+1,
            state='pending',reviewer=NULL WHERE id=?""",
            *args,
            key,
        )
    else:
        key = uid()
        execute(
            """INSERT INTO offering_specifications(name,category,unit,attributes,author,id,community_id,state)
                   VALUES(?,?,?,?,?,?,?,'pending')""",
            *args,
            key,
            cid,
        )
    audit("specification.submit", key, cid)
    return {"id": key}


def decide(key):
    fields("version", "approve")
    s = get("offering_specifications", key)
    independent(s["community_id"], s["author"])
    version(s)
    if s["state"] != "pending":
        abort(409)
    state = reviewed()
    execute(
        "UPDATE offering_specifications SET state=?,reviewer=?,version=version+1 WHERE id=?",
        state,
        g.user["id"],
        key,
    )
    audit("specification." + state, key, s["community_id"])
    return {"state": state}


def compatible(s, cid, x):
    if (
        s["community_id"] != cid
        or s["state"] != "approved"
        or any(s[k] != x[k] for k in ("unit", "category"))
    ):
        abort(409)


def bind(rec, key, minimum, increment):
    cid = rec["community_id"]
    s = get("offering_specifications", key)
    item = details(rec)
    compatible(s, cid, item)
    if not pub.visible(rec) or item["beneficiary"] != "local":
        abort(409)
    pid = rec["provider_id"]
    pickup = json.loads(s["attributes"]).get("pickup")
    if item["category"] == "product" and pickup not in points(cid):
        abort(409)
    from .reservations import active

    if active(listing=rec["id"]):
        abort(409)
    revision = one(
        "SELECT max(version) v FROM listing_revisions WHERE listing_id=?", rec["id"]
    )["v"]
    execute(
        """INSERT OR REPLACE INTO listing_specifications VALUES(?,?,?,?,?,?,?,?)""",
        rec["id"],
        key,
        cid,
        pub.number(minimum, 1, 1000000),
        pub.number(increment, 1, 1000000),
        g.user["id"],
        revision,
        pickup,
    )
    execute(
        """INSERT OR IGNORE INTO rotation_entries(specification,community_id,provider_id,position)
           SELECT ?,?,?,coalesce(max(position),0)+1 FROM rotation_entries WHERE specification=?""",
        key,
        cid,
        pid,
        key,
    )
    audit("specification.link", rec["public_id"], cid, provider=pid)


def listings(cid):
    result = []
    for x in rows(
        "SELECT * FROM publication_permissions WHERE kind='listing' AND community_id=?",
        cid,
    ):
        if pub.visible(x):
            item = details(x)
            binding = one(
                "SELECT * FROM listing_specifications WHERE listing_id=?", x["id"]
            )
            result.append(
                {
                    "id": x["public_id"],
                    "version": x["version"],
                    "title": pub.data_for(x)["title"],
                    "category": item["category"],
                    "unit": item["unit"],
                    "price": item["price"],
                    "place": item.get("point"),
                    "provider": pub.provider(x)["display_name"],
                    "specification": binding and binding["specification"],
                    "minimum": binding and binding["minimum"],
                    "increment": binding and binding["increment"],
                }
            )
    return result
