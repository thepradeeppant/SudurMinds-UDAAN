from backend.app.db import uid
from test_earnings_demo import setup


def test_dispute(trip):
    c = setup(trip)
    x = c.t.get("trips/DEMO-WALK/payments")["items"][0]
    url = "financial-reviews/" + x["id"]
    issue = c.t.api(url, key=uid(), reason="Amount mismatch")
    assert c.get(c.url)["metrics"]["net"] == 2035000
    c.t.api(url, 403, issue=issue["id"], key=uid(), reason="self")
    c.reviewer.api(url, key=uid(), issue=issue["id"], reason="Checked")
    assert c.get(c.url)["metrics"]["net"] == 2085000
