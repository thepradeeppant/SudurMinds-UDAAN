from flask import abort, current_app, request

from .. import discovery, routing
from . import api


@api.get("/discovery/outline")
def outline():
    from ..regional_data import read

    if current_app.config["APP_ENV"] not in ("demo", "development", "testing"):
        abort(404)
    return {"districts": read("districts"), "attribution": read("attribution")}


@api.get("/discovery/places")
def find_places():
    term = request.args.get("q", "").strip().casefold()
    return {
        "places": [
            p
            for p in discovery.places()
            if any(term in s.casefold() for s in p.get("aliases", []))
            or any(
                term in p[k].casefold()
                for k in ("name_en", "name_ne", "district", "municipality")
            )
        ]
    }


@api.get("/discovery/options")
def route_options():
    return {
        "mode": "regional" if local_preview() else routing.mode(),
        "max_stops": current_app.config["ROUTING_MAX_STOPS"],
        "transport": ["car", "taxi"],
    }


@api.post("/discovery/search")
@api.post("/discovery/recalculate")
@api.post("/discovery/suggest-order")
def route_search():
    if local_preview():
        from ..regional_routes import preview
        from ..security import now

        start, end, *_ = discovery.parameters()
        try:
            return preview(start["public_id"], end["public_id"]) | {
                "estimated_at": now()
            }
        except routing.RouteError:
            return {"mode": "browse", "reason": "unreachable"}
    if routing.mode() == "browse":
        return {"mode": "browse", "reason": "disabled"}
    try:
        return discovery.discover(request.path.endswith("/suggest-order"))
    except routing.RouteError as error:
        return {"mode": "browse", "reason": str(error)}


def local_preview():
    return current_app.config["APP_ENV"] == "development" and routing.mode() == "browse"
