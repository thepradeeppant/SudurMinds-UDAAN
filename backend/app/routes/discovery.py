from flask import current_app, request

from .. import discovery, routing
from . import api


@api.get("/discovery/places")
def find_places():
    term = request.args.get("q", "").strip().casefold()
    return {
        "places": [
            p
            for p in discovery.places()
            if any(
                term in p[k].casefold()
                for k in ("name_en", "name_ne", "district", "municipality")
            )
        ]
    }


@api.get("/discovery/options")
def route_options():
    return {
        "mode": routing.mode(),
        "max_stops": current_app.config["ROUTING_MAX_STOPS"],
        "transport": ["car", "taxi"],
    }


@api.post("/discovery/search")
@api.post("/discovery/recalculate")
@api.post("/discovery/suggest-order")
def route_search():
    if routing.mode() == "browse":
        return {"mode": "browse", "reason": "disabled"}
    try:
        return discovery.discover(request.path.endswith("/suggest-order"))
    except routing.RouteError as error:
        return {"mode": "browse", "reason": str(error)}
