def test_eight_items(trip):
    c, p = trip
    plan = c.api("planner/recalculate", **p)["plan"]
    assert not plan["issues"], plan["issues"]
    assert [x["cost"] // 100 for x in plan["items"]] == [
        1000,
        350,
        400,
        300,
        500,
        1200,
        200,
        300,
    ]
    s = plan["summary"]
    assert (s["total"], s["local"], s["local_percent"], s["providers"]) == (
        425000,
        325000,
        76.47,
        2,
    )
    del p["items"][2]
    s = c.api("planner/recalculate", **p)["plan"]["summary"]
    assert (s["total"], s["local"], s["local_percent"]) == (385000, 285000, 74.03)


def test_unknown_cost(trip):
    c, p = trip
    p["expenses"] = {"transport": None, "park": 35000, "tax": 0}
    result = c.api("planner/recalculate", **p)["plan"]
    assert "costs" in result["issues"]
    assert result["summary"]["missing"] == ["transport"]
    assert result["summary"]["external"] == 135000


def test_unclassified_is_not_a_local_provider(trip):
    from backend.app.db import execute, get_db

    c, p = trip
    with get_db():
        execute(
            "UPDATE listing_planning_details SET beneficiary='unknown' WHERE fixture='lunch'"
        )
    s = c.api("planner/recalculate", **p)["plan"]["summary"]
    assert (s["local"], s["unknown"], s["unassigned"]) == (290000, 35000, 1)
