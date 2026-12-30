from datetime import timedelta
from unittest.mock import patch

from backend.app.availability import local_now
from backend.app.db import execute, get_db, rows
from backend.app.migrations import upgrade
from test_accounts import Client


def setup_routes(app):
    assert app.testing
    upgrade()
    app.config["APP_ENV"] = "demo"
    try:
        with patch("backend.app.commands.hash_password", return_value="disabled"):
            result = app.test_cli_runner().invoke(args=["seed-demo"])
            assert result.exit_code == 0
    finally:
        app.config["APP_ENV"] = "testing"
    client = Client(app, "visitor")
    places = client.get("discovery/places")["places"]
    points = rows("SELECT public_id FROM meeting_points WHERE is_primary=1 ORDER BY id")
    params = {
        "origin": places[0]["public_id"],
        "destination": places[1]["public_id"],
        "scope": "trip",
        "limit": 30,
        "transport": "car",
        "selected": [],
        "departure": (local_now().date() + timedelta(days=1)).isoformat() + "T07:00",
    }
    return client, params, [r["public_id"] for r in points]


def test_boundary_and_departure(corridor):
    c, p, ids = corridor
    p["limit"] = 20
    result = c.api("discovery/search", **p)
    assert [i["point"]["public_id"] for i in result["matches"]] == ids[:1]
    assert result["matches"][0]["individual"] == 1200
    assert result["matches"][0]["available"]
    assert {x["duration"] for x in result["matches"][0]["offers"]} == {0, 60}
    selected = c.api("discovery/recalculate", **{**p, "selected": ids[:1]})
    assert (selected["baseline"], selected["total"], selected["extra"]) == (
        5400,
        6600,
        1200,
    )
    p["limit"] = 19
    assert c.api("discovery/search", **p)["matches"] == []
    p.update(limit=180, departure=p["departure"][:-5] + "18:00")
    assert not c.api("discovery/search", **p)["matches"]
    assert len(c.api("discovery/search", **p, include_unavailable=True)["matches"]) == 3


def test_multi_stop(corridor):
    c, p, ids = corridor
    a, b, d = ids
    p.update(limit=180, selected=[b, a])
    reverse = c.api("discovery/recalculate", **p)
    assert reverse["total"] == 170 * 60
    order = c.api("discovery/suggest-order", **p)
    assert order["selected"] == [a, b] and order["extra"] == 25 * 60
    p.update(selected=[b, a], limit=25)
    assert not c.api("discovery/search", **p)["within"]
    p["scope"] = "stop"
    assert c.api("discovery/search", **p)["within"]
    p.update(selected=[a, b, d], limit=60)
    assert c.api("discovery/recalculate", **p)["total"] == 130 * 60
    for bad in ([a, b, d, "fourth"], [a, a], None):
        c.api("discovery/search", 400, **{**p, "selected": bad})


def test_inaccessible_and_revalidate(corridor):
    c, p, ids = corridor
    with get_db():
        execute("UPDATE meeting_points SET car_access=0 WHERE public_id=?", ids[0])
        execute(
            "UPDATE meeting_points SET expires_at=unixepoch()-1,verified_at=unixepoch()-1000 WHERE public_id=?",
            ids[1],
        )
        execute(
            "UPDATE publication_permissions SET state='withdrawn' WHERE community_id=3"
        )
    p.update(selected=ids, limit=180)
    result = c.api("discovery/search", **p)
    assert result["matches"] == [] and result["removed"] == 3
    assert result["inaccessible"] == 2
    p["transport"] = "taxi"
    assert c.api("discovery/search", **p)["selected"] == ids[:1]
    assert len(c.get("discovery/places?q=dhanga")["places"]) == 1
    for change in (
        {"origin": p["destination"]},
        {"departure": "yesterday"},
        {"transport": "bike"},
        {"limit": 181},
        {"limit": True},
    ):
        c.api("discovery/search", 400, **{**p, **change})


def test_ambiguous_place_and_browse_mode(corridor):
    c, p, _ = corridor
    with get_db():
        execute(
            """INSERT INTO places(public_id,name_en,name_ne,district,municipality,latitude,longitude,precision,source,verification_status)
                   SELECT 'other',name_en,name_ne,'Other','Town',latitude,longitude,precision,source,'demo' FROM places WHERE public_id=?""",
            p["origin"],
        )
    matches = c.get("discovery/places?q=dhangadhi")["places"]
    assert len(matches) == 2 and matches[0]["district"] != matches[1]["district"]
    c.api("discovery/search", 400, **{**p, "origin": "Dhangadhi"})
    c.app.config["ROUTING_MODE"] = "browse"
    assert c.get("discovery/places")["places"] == []
    assert c.api("discovery/search", **p) == {"mode": "browse", "reason": "disabled"}


def test_request_only_reuse_and_point_fallback(corridor, monkeypatch):
    from backend.app import routing
    from backend.app.db import one

    c, p, ids = corridor
    original = routing.road
    calls = []

    def count(points):
        calls.append(tuple(row["public_id"] for row in points))
        return original(points)

    monkeypatch.setattr(routing, "road", count)
    with get_db():
        execute(
            "UPDATE meeting_points SET car_access=1 WHERE name_en='Demo hall Closed'"
        )
        execute("UPDATE meeting_points SET is_primary=0 WHERE public_id=?", ids[0])
        execute(
            "UPDATE meeting_points SET is_primary=1 WHERE name_en='Demo hall Closed'"
        )
    hidden = one(
        "SELECT public_id FROM meeting_points WHERE name_en='Demo hall Closed'"
    )["public_id"]
    for _ in range(2):
        calls.clear()
        result = c.api("discovery/search", **p)
        assert result["matches"][0]["point"]["public_id"] == ids[0]
        assert (p["origin"], hidden, p["destination"]) in calls
        assert len(calls) == len(set(calls)) == 5
