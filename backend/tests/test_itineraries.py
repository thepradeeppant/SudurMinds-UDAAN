from backend.app.db import execute, get_db, one


def saved(c, p):
    c.register()
    plan = c.api("planner/recalculate", **p)["plan"]
    payload = dict(**p, name="Test trip", estimate=plan["estimate"])
    data = c.api("itineraries", 201, **payload)
    return "itineraries/" + data["public_id"], payload


def test_changes(trip):
    c, p = trip
    path, payload = saved(c, p)
    assert not c.get(path)["changed"]
    with get_db():
        execute(
            "UPDATE listings SET price=45000 WHERE id=(SELECT listing_id FROM listing_planning_details WHERE fixture='craft')"
        )
    current = c.api(path + "/revalidate")
    assert (
        current["changed"]
        and current["previous"]["total"] == 425000
        and current["plan"]["summary"]["total"] == 430000
    )
    payload.update(version=1, estimate=current["review"])
    c.api(path, 409, "PATCH", **payload)
    c.api(path + "/acknowledge", **payload, review=current["review"])
    assert not c.get(path)["changed"]
    c.api(path, 409, "PATCH", **payload)
    with get_db():
        execute(
            "UPDATE publication_permissions SET state='withdrawn' WHERE id=(SELECT listing_id FROM listing_planning_details WHERE fixture='craft')"
        )
    data = c.get(path)
    assert data["missing_count"] == 1 and "Artisan workshop" not in str(data)
    c.api(path, 200, "DELETE", version=2)
    assert not one("SELECT * FROM itinerary_items")


def test_limit_and_cleanup(trip):
    c, p = trip
    _, payload = saved(c, p)
    for _ in range(9):
        c.api("itineraries", 201, **payload)
    c.api("itineraries", 409, **payload)
    with get_db():
        execute("UPDATE itineraries SET created_at=1,expires_at=2")
    assert c.get("itineraries")["itineraries"] == []
    assert c.app.test_cli_runner().invoke(args=["cleanup-expired"]).exit_code == 0
    assert not one("SELECT * FROM itineraries")
