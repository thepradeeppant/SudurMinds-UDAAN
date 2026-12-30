"""Only public waypoints cross this boundary. No network transport is registered in Phase 04."""

from decimal import ROUND_CEILING, Decimal, InvalidOperation

from flask import current_app

from .demo_routes import route


class RouteError(Exception):
    pass


def mode():
    config = current_app.config
    if config["APP_ENV"] in ("demo", "testing"):
        return "demo" if config["ROUTING_MODE"] == "demo" else "browse"
    if (
        config["ROUTING_MODE"] == "live"
        and config["EXTERNAL_ROUTING_ENABLED"]
        and config["ROUTING_PROVIDER"] == "openrouteservice"
        and config["ROUTING_API_KEY"]
        and current_app.extensions.get("approved_routing_transport")
    ):
        return "live"
    return "browse"


def extra(direct, via):
    delta = via - direct
    if delta < 0:
        raise RouteError("inconsistent")
    return delta


def within(limit, individual, combined, scope):
    return (max(individual, default=0) if scope == "stop" else combined) <= limit * 60


def road(points):
    if mode() == "demo":
        from .regional_data import directory
        if points and points[0].get("public_id") in directory():
            from .regional_routes import road as regional_road
            return regional_road(points)
        return route(points)
    if mode() != "live":
        raise RouteError("disabled")
    return hosted(points, current_app.extensions["approved_routing_transport"])


def hosted(points, transport):
    # Fixed driving profile, no traffic. Keep key, queries and raw provider errors out of responses.
    config = current_app.config
    try:
        status, body = transport(
            profile="driving-car",
            coordinates=[[p["longitude"], p["latitude"]] for p in points],
            key=config["ROUTING_API_KEY"],
            timeout=config["ROUTING_TIMEOUT_SECONDS"],
        )
        if status == 429:
            raise RouteError("quota")
        if status == 404:
            raise RouteError("unreachable")
        if status != 200:
            raise RouteError("outage")
        feature = body["features"][0]
        coords = feature["geometry"]["coordinates"]
        legs = [Decimal(str(s["duration"])) for s in feature["properties"]["segments"]]
        if (
            len(legs) != len(points) - 1
            or len(coords) < 2
            or any(not n.is_finite() or n < 0 or n > 86400 for n in legs)
        ):
            raise RouteError("invalid")
        if any(not (-180 <= lon <= 180 and -90 <= lat <= 90) for lon, lat in coords):
            raise RouteError("invalid")
        return {
            "seconds": sum(legs),
            "legs": legs,
            "geometry": [[lat, lon] for lon, lat in coords],
        }
    except TimeoutError as exc:
        raise RouteError("timeout") from exc
    except (
        OSError,
        KeyError,
        IndexError,
        TypeError,
        ValueError,
        InvalidOperation,
    ) as exc:
        raise RouteError("outage") from exc


def seconds(n):
    return int(Decimal(n).to_integral_value(rounding=ROUND_CEILING))
