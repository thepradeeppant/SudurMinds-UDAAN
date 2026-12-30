from backend.app.db import uid
from test_earnings_demo import setup


def test_limits(trip):
    c = setup(trip)
    x = next(i for i in c.get(c.url)["items"] if i["part"] == "DEMO-FARM")
    path = "payments/" + x["events"][0]["id"] + "/refunds"
    c.api(path, 409, amount=25001, reason="too much", reference="test", key=uid())
    assert x["refunded"] == 5000 and x["net"] == 25000 and x["outstanding"] == 0
