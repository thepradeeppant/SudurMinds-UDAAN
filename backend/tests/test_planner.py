def test_constraints_and_regeneration(trip):
    c, p = trip
    p["items"][2]["locked"] = True
    p["preferences"].update(required=["workshop"])
    first = c.api("planner/regenerate", **p)
    assert first["plans"]
    for x in first["plans"]:
        assert any(i["locked"] and i["id"] == p["items"][2]["id"] for i in x["items"])
        assert not x["issues"]
    p["preferences"]["budget_paisa"] = 100
    failed = c.api("planner/regenerate", **p)
    assert not failed["plans"] and "budget" in failed["reasons"]
    p["items"] = []
    failed = c.api("planner/generate", **p)
    assert not failed["plans"] and "budget" in failed["reasons"]
    p["preferences"]["budget_paisa"] = 500000
    p["preferences"]["limit"] = 19
    assert not c.api("planner/generate", **p)["plans"]


def test_no_unverified_route(trip):
    c, p = trip
    c.app.config["ROUTING_MODE"] = "browse"
    r = c.api("planner/generate", **p)
    assert not r["plans"] and "routing" in r["reasons"]
    assert r["partial"]["drive"] is None
    assert r["map"] is None


def test_missing_stay_capacity_blocks_instead_of_crashing(trip):
    from backend.app.db import execute, get_db

    c, payload = trip
    with get_db():
        execute("UPDATE listings SET content=json_remove(content,'$.rooms','$.beds') WHERE category='stay'")
    result = c.api("planner/recalculate", **payload)
    assert "rooms" in result["plan"]["issues"]


def test_inputs(trip):
    c, p = trip
    for k, v in [
        ("travellers", 51),
        ("days", 0),
        ("days", 4),
        ("budget_paisa", -1),
        ("mode", "bad"),
        ("selected", []),
        ("latitude", 27),
    ]:
        c.api(
            "planner/generate", 400, **{**p, "preferences": {**p["preferences"], k: v}}
        )
    c.api("planner/recalculate", 400, **p, price=1)
