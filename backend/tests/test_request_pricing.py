from backend.app.db import uid


def test_totals(order):
    order.issue()
    p = order.c.get(order.url)["parts"][0]
    assert [i["cost"] for i in p["items"]] == [700000, 1000000, 200000]
    assert p["total"] == 1900000 and p["total"] // p["guests"] == 95000
    assert p["quotes"][0]["total"] == 1900000
    order.draft.update(basis="person", budget=100000)
    assert order.c.api("requests/preview", draft=order.draft)["budget"] == 2000000


def test_budget(order):
    key = order.issue(fees=[{"label": "Packing", "amount": 200000}])
    url = "quotes/" + key + "/accept"
    order.c.api(url, 409, key=uid(), version=3, ack=True)
    order.c.api(url, key=uid(), version=3, ack=True, budget=2100000)
    assert order.c.get(order.url)["budget"] == 2100000
