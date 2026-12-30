from backend.app.marketplace import UNITS
from test_marketplace import offer


def test_prices_and_categories(market):
    m = market
    path = m.path + "/listings"
    for bad in [-1, 1.5, 0, True, "123"]:
        m.local.api(path, 400, **{**offer(), "price": bad})
    for category, units in UNITS.items():
        data = offer(category == "product")
        data.update(category=category, unit=units[0], free=True, price=0)
        if category == "stay":
            data.update(rooms=4, beds=8)
        r = m.local.api(path, 201, **data)
        assert r["free"] and r["category"] == category
    m.local.api(path, 400, **{**offer(), "minimum": 9})
    m.local.api(path, 400, **{**offer(), "unit": "room_night"})
