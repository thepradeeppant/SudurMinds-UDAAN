from flask import abort, current_app, request

from .. import publication as pub
from ..availability import day, public_schedule
from ..db import rows
from ..marketplace import details
from . import api


def demo():
    return current_app.config["APP_ENV"] in ("demo", "testing")


def community_info(rec, full=False):
    result = pub.public_fields(rec)
    if demo() and "fictional" in (rec["authority"] or ""):
        from ..db import one
        from ..demo_guides import GUIDES
        from ..demo_stops import CRAFTS, HOSTS, MEALS

        place = one(
            """SELECT p.name_en FROM regional_destinations d JOIN places p ON p.id=d.place_id
            WHERE d.community_id=? AND p.verification_status='demo' AND p.status='active'""",
            rec["community_id"],
        )
        host = HOSTS.get(place["name_en"]) if place else None
        if host:
            result["specialties"] = [MEALS[m][0] for m in host.meals] + [
                CRAFTS[host.craft][0]
            ]
            notes = [GUIDES[k] for k in host.reading]
            result["topics"] = [[n["title"], n["title_ne"]] for n in notes]
            if full:
                result["guide"] = notes
    return result


def communities():
    for rec in rows(
        "SELECT * FROM publication_permissions WHERE kind='community' AND state='published'"
    ):
        if pub.visible(rec):
            yield community_info(rec)


@api.get("/public/communities")
def public_communities():
    return {"communities": list(communities()), "demo": demo()}


@api.get("/public/communities/<public>")
def community_detail(public):
    rec = pub.gate(public)
    if rec["kind"] != "community" or not pub.visible(rec):
        abort(404)
    profiles = [
        pub.public_fields(p)
        for p in rows(
            "SELECT * FROM publication_permissions WHERE kind='provider' AND community_id=?",
            rec["community_id"],
        )
        if pub.visible(p)
    ]
    return {**community_info(rec, full=True), "providers": profiles, "demo": demo()}


def item(rec, wanted=None, group=1):
    offer = details(rec, available=True)
    result = {
        **pub.public_fields(rec),
        **offer,
        **public_schedule(rec, offer, wanted, group),
    }
    for kind in ("community", "provider"):
        result[kind] = pub.public_fields(pub.profile(kind, rec[kind + "_id"]))
    if demo() and "fictional" in (rec["authority"] or ""):
        from ..demo_photos import illustration

        illustration(result)
    return result


@api.get("/public/listings/<public>")
def listing_detail(public):
    rec = pub.gate(public)
    if rec["kind"] != "listing" or not pub.visible(rec):
        abort(404)
    return {**item(rec), "demo": demo()}


@api.get("/public/listings")
def search():
    q = request.args

    def integer(k, default):
        if not q.get(k):
            return default
        try:
            return pub.number(int(q[k]))
        except ValueError:
            abort(400)

    group = integer("group", None)
    low, high = integer("min", 0), integer("max", 10**10)
    page = integer("page", 1)
    if low > high or page < 1 or group == 0:
        abort(400)
    wanted = day(q["date"]) if q.get("date") else None
    term = q.get("q", "").strip().casefold()
    access = q.get("access")
    if access and access not in pub.ACCESS:
        abort(400)
    matches = []
    for rec in rows(
        """SELECT x.* FROM publication_permissions x JOIN listings l ON x.id=l.id
        WHERE x.state='published' AND l.price BETWEEN ? AND ? AND (?='' OR l.category=?)
        AND (?='' OR x.community_id IN (SELECT community_id FROM publication_permissions
        WHERE kind='community' AND public_id=?))""",
        low,
        high,
        q.get("category", ""),
        q.get("category", ""),
        q.get("community", ""),
        q.get("community", ""),
    ):
        if not pub.visible(rec):
            continue
        r = item(rec, wanted, group or 1)
        if q.get("community") and q["community"] != r["community"]["public_id"]:
            continue
        if q.get("unit") and q["unit"] != r["unit"]:
            continue
        if (
            group
            and r["category"] != "product"
            and not r["minimum"] <= group <= r["capacity"]
        ):
            continue
        if (wanted or q.get("available") == "yes") and not r["available"]:
            continue
        if access and r.get(access) != "yes":
            continue
        if q.get("language", "").casefold() not in r.get("languages", "").casefold():
            continue
        words = [
            obj.get(k, "")
            for obj in (r, r["community"], r["provider"])
            for k in ("title", "alt_title", "description", "alt_description")
        ]
        if term in " ".join(words + [r["category"]]).casefold():
            matches.append(r)
    if q.get("sort") == "price":
        matches.sort(key=lambda x: (x["unit"], x["price"]))
    elif q.get("sort") == "name":
        matches.sort(key=lambda x: x["title"].casefold())
    else:
        matches.sort(
            key=lambda x: (term not in x["title"].casefold(), not x["available"])
        )
    return {
        "listings": matches[(page - 1) * 12 : page * 12],
        "total": len(matches),
        "demo": demo(),
    }
