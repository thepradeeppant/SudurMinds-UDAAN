from backend.app.db import uid
from test_earnings_demo import setup
from test_payments import verify


def test_reverse(trip):
    c = setup(trip)
    x = next(i for i in c.get(c.url)["items"] if i["part"] == "DEMO-WALK")
    path = "payments/" + x["events"][0]["id"] + "/reverse"
    key = c.api(path, key=uid(), reason="incorrect", reference="r1")["id"]
    verify(c, key)
    c.api(path, 409, key=uid(), reason="again", reference="r2")
    x = c.t.get("trips/DEMO-WALK/payments")["items"][0]
    assert x["net"] == 0 and x["outstanding"] == 50000
