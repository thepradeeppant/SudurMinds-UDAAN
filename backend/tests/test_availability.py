from backend.app.availability import day
from test_marketplace import offer, slot


def test_inventory_calendar(market):
    m = market
    product = m.create(True)
    path = "listings/" + product["public_id"]
    m.local.api(
        path + "/inventory", 400, "PUT", quantity=-1, version=product["version"]
    )
    assert m.local.get(path)["quantity"] == 5
    a = m.create()
    r = m.local.api(m.path + "/listings", 201, **offer())
    calendar = "listings/" + r["public_id"] + "/availability"
    s = slot()
    s["weekday"] = day(s["first_day"]).weekday()
    m.local.api(calendar, 409, "PUT", slots=[s], version=1)
    m.local.api(calendar, 200, "PUT", slots=[s], blackouts=[s["first_day"]], version=1)
    m.local.api(calendar, 409, "PUT", slots=[], version=1)
    assert m.local.get("listings/" + a["public_id"])["slots"]
    m.local.api(calendar, 200, "PUT", slots=[slot("Different studio")], version=2)
