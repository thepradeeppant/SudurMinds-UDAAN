from datetime import datetime, timedelta
from itertools import permutations

from flask import abort, current_app, g

from . import publication as pub
from . import routing
from .availability import KTM, local_now, public_schedule
from .db import rows
from .marketplace import details
from .meeting_points import arrivals
from .security import now
from .validation import choice, fields, text


def places():
    demo = routing.mode() == "demo"
    from .regional_data import directory, visible_places
    if current_app.config["APP_ENV"]=="development" and routing.mode()=="browse":
        return list(directory().values())
    data=rows(
        """SELECT public_id,name_en,name_ne,district,municipality,latitude,longitude FROM places
         WHERE status='active' AND verification_status=? AND (? OR (verified_at IS NOT NULL AND verified_at<=?))
         AND id NOT IN (SELECT place_id FROM regional_destinations)
         ORDER BY id""",
        "demo" if demo else "verified",
        demo,
        now(),
    )
    return data + (visible_places() if demo else [])


def parameters():
    fields(
        "origin",
        "destination",
        "departure",
        "transport",
        "limit",
        "scope",
        "selected",
        "include_unavailable",
    )
    a, b = text("origin"), text("destination")
    directory = {p["public_id"]: p for p in places()}
    if a == b or a not in directory or b not in directory:
        abort(400)
    try:
        departure = datetime.strptime(text("departure"), "%Y-%m-%dT%H:%M").replace(
            tzinfo=KTM
        )
    except ValueError:
        abort(400)
    if (
        departure < local_now().replace(second=0, microsecond=0)
        or departure.year >= 9999
    ):
        abort(400)
    selected = g.data.get("selected", [])
    show = g.data.get("include_unavailable", False)
    if (
        not isinstance(selected, list)
        or len(selected) > current_app.config["ROUTING_MAX_STOPS"]
        or any(not isinstance(x, str) or len(x) > 80 for x in selected)
        or len(set(selected)) != len(selected)
        or type(show) != bool
    ):
        abort(400)
    return (
        directory[a],
        directory[b],
        departure,
        selected,
        choice("transport", ("car", "taxi")),
        choice("scope", ("stop", "trip")),
        pub.number(g.data.get("limit"), 0, 180),
        show,
    )


def offerings(cid):
    return [
        rec
        for rec in rows(
            "SELECT * FROM publication_permissions WHERE kind='listing' AND community_id=? AND state='published'",
            cid,
        )
        if pub.visible(rec)
    ]


def experiences(offers, arrival):
    result = []
    for rec in offers:
        data = details(rec,available=True)
        times = public_schedule(rec, data, arrival.date(), after=arrival)
        content = pub.data_for(rec)
        result.append(
            {
                "public_id": rec["public_id"],
                "duration": data["duration"],
                "category": data["category"],
                "price": data["price"],
                "unit": data["unit"],
                "free": data["free"],
                "available": times["available"],
                "time": times["times"][0]["start"] if times["available"] else None,
                **{k: content.get(k) for k in ("title", "alt_title", "language")},
            }
        )
    return sorted(result, key=lambda x: not x["available"])


def discover(suggest=False):
    start, end, departure, requested, transport, scope, limit, show = parameters()
    if routing.mode() == "browse":
        raise routing.RouteError("disabled")
    cache = {}

    def via(stops):
        key = tuple(p["public_id"] for p in stops)
        if key not in cache:
            cache[key] = routing.road([start, *stops, end])
        return cache[key]

    base = via([])
    regional=base.get("source")=="osm-local"
    candidates = {}
    inaccessible = 0
    for community in rows(
        "SELECT * FROM publication_permissions WHERE kind='community' AND state='published' ORDER BY id"
    ):
        if not pub.visible(community):
            continue
        cid = community["community_id"]
        if routing.mode()=="demo" and regional!=bool(rows("SELECT 1 FROM regional_destinations WHERE community_id=?",cid)):
            continue
        offers = offerings(cid)
        if not offers:
            continue
        for point in arrivals(cid, transport):
            try:
                single = via([point])
                delta = routing.extra(base["seconds"], single["seconds"])
            except routing.RouteError as exc:
                if str(exc) == "unreachable":
                    continue
                raise
            candidates[point["public_id"]] = (point, delta, community, offers)
            break
        else:
            inaccessible += 1
    chosen = [key for key in requested if key in candidates]

    def ordered(keys):
        return via([candidates[k][0] for k in keys])

    if suggest and len(chosen) > 1:
        if routing.mode() == "demo":
            chosen = list(
                min(permutations(chosen), key=lambda order: ordered(order)["seconds"])
            )
        else:
            chosen.sort(key=lambda k: ordered([k])["legs"][0])
    journey = ordered(chosen)
    combined = routing.extra(base["seconds"], journey["seconds"])
    result = []
    for key, (point, delta, community, offers) in candidates.items():
        keys = chosen if key in chosen else [*chosen, key]
        try:
            trial = ordered(keys) if len(keys) <= 3 else ordered([key])
        except routing.RouteError as exc:
            if str(exc) == "unreachable":
                inaccessible += 1
                continue
            raise
        extra = routing.extra(base["seconds"], trial["seconds"])
        allowed = routing.within(limit, [candidates[k][1] for k in keys], extra, scope)
        if key not in chosen and not allowed:
            continue
        index = keys.index(key) if len(keys) <= 3 else 0
        arrival = departure + timedelta(
            seconds=routing.seconds(sum(trial["legs"][: index + 1]))
        )
        options = experiences(offers, arrival)
        available = any(item["available"] for item in options)
        if not available and not show and key not in chosen:
            continue
        result.append(
            {
                "point": point,
                "community": pub.public_fields(community),
                "individual": routing.seconds(delta),
                "combined": routing.seconds(extra),
                "available": available,
                "offers": options,
                "arrival": arrival.isoformat(),
            }
        )
    result.sort(key=lambda x: (not x["available"], x["combined"]))
    return {
        "mode": routing.mode(),
        "source": journey.get("source","controlled" if routing.mode()=="demo" else "openrouteservice"),
        "meters":journey.get("meters"),
        "estimated_at": now(),
        "baseline": routing.seconds(base["seconds"]),
        "geometry": journey["geometry"],
        "direct": base["geometry"],
        "total": routing.seconds(journey["seconds"]),
        "extra": routing.seconds(combined),
        "selected": chosen,
        "removed": len(requested) - len(chosen),
        "inaccessible": inaccessible,
        "matches": result,
        "within": routing.within(
            limit, [candidates[k][1] for k in chosen], combined, scope
        ),
    }
