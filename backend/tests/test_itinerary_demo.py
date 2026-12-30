from test_discovery import setup_routes


def fixture_data(app):
    c, p, points = setup_routes(app)
    runner = app.test_cli_runner()
    assert runner.invoke(args=["seed-itinerary-demo"]).exit_code != 0
    app.config["APP_ENV"] = "demo"
    try:
        result = runner.invoke(args=["seed-itinerary-demo"])
        if result.exit_code:
            raise result.exception
        assert runner.invoke(args=["seed-itinerary-demo"]).exit_code != 0
    finally:
        app.config["APP_ENV"] = "testing"
    p.update(
        days=2,
        travellers=1,
        interests=[],
        selected=points[:1],
        budget_basis="group",
        budget_paisa=500000,
        mode="best_experience",
        accommodation="community",
    )
    demo = c.get("planner/options")["sample"]
    return c, {
        "preferences": p,
        "expenses": {"park": 0, "tax": 0, "transport": 0},
        "items": demo["items"],
    }


def test_isolation(trip):
    c, p = trip
    assert len(p["items"]) == 8
    c.app.config["APP_ENV"] = "production"
    assert not c.get("planner/options")["sample"]
    assert c.app.test_cli_runner().invoke(args=["seed-itinerary-demo"]).exit_code != 0
