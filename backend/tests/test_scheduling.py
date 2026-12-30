from backend.app.db import execute, get_db


def test_conflicts(trip):
    c, p = trip

    def issues():
        return c.api("planner/recalculate", **p)["plan"]["issues"]

    lunch = p["items"][1]
    lunch.update(start=530, locked=True)
    assert {"overlap", "closed", "locked"} <= set(issues())
    lunch.update(start=675)
    p["preferences"].update(travellers=9)
    assert "capacity" in issues()
    p["preferences"].update(travellers=1)
    p["items"][-1]["quantity"] = 35
    assert "stock" in issues()
    p["items"][-1]["quantity"] = 1
    p["preferences"]["departure"] = p["preferences"]["departure"][:-5] + "08:30"
    assert "arrival" in issues()
    p["preferences"]["latest"] = 560
    assert "deadline" in issues()
    del p["items"][5]
    assert "night" in issues()


def test_closure(trip):
    c, p = trip
    with get_db():
        execute(
            "INSERT INTO availability_exceptions SELECT listing_id, first_day FROM availability_rules JOIN service_resources ON service_resources.id=resource_id WHERE name='craft'"
        )
    assert "closed" in c.api("planner/recalculate", **p)["plan"]["issues"]


def test_preferences(trip):
    c, p = trip
    p["preferences"].update(diet_required=True, diet="vegan", access=["wheelchair"])
    assert {"diet", "access"} <= set(
        c.api("planner/recalculate", **p)["plan"]["issues"]
    )
    p["preferences"].update(diet="vegetarian", access=["step_free"])
    assert not c.api("planner/recalculate", **p)["plan"]["issues"]


def test_two_nights_and_late_checkout(trip):
    c, p = trip
    p["preferences"].update(days=3, budget_paisa=600000)
    p["items"].append({**p["items"][5], "day": 2})
    with get_db():
        execute("""INSERT INTO availability_rules(listing_id,resource_id,first_day,last_day,start_min,end_min,capacity,editor)
             SELECT listing_id,resource_id,date(first_day,'+1 day'),date(first_day,'+1 day'),start_min,end_min,capacity,editor
             FROM availability_rules WHERE listing_id=(SELECT listing_id FROM listing_planning_details WHERE fixture='night')""")
    result = c.api("planner/recalculate", **p)["plan"]
    assert not result["issues"]
    assert result["summary"]["total"] == 545000
