from backend.app.db import uid
from test_earnings_demo import draft, setup


def test_direct_and_replay(trip):
    c = setup(trip)
    data = draft(c)
    c.provider.api("payments", 403, **(data | {"channel": "simulated"}))
    c.provider.api("payments", 409, **(data | {"amount": 40001}))
    key = c.provider.api("payments", **data)["id"]
    c.provider.api("payments", 409, **(data | {"amount": 1}))
    c.provider.api("payments", 409, **(data | {"key": uid()}))
    path = "payments/" + key + "/verify"
    ack = {"key": uid(), "approve": True, "evidence": "receipt"}
    c.provider.api(path, 403, **ack)
    for _ in range(2):
        c.t.api(path, **ack)
    assert c.t.get("trips/DEMO-CRAFT/payments")["items"][0]["net"] == 40000
    assert c.get(c.url)["balances"]["outstanding"] == 95000
