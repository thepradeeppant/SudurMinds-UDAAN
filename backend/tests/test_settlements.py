from backend.app.db import uid
from test_earnings_demo import setup
from test_payments import verify


def test_partial_settlement(trip):
    c = setup(trip)
    x = next(i for i in c.get(c.url)["items"] if i["part"] == "DEMO-DUE")
    data = {
        "amount": 25000,
        "channel": "cash",
        "reference": uid(),
        "key": uid(),
        "version": x["version"],
        "earning": x["id"],
        "part": x["part"],
    }
    c.api("settlements", 409, **(data | {"amount": 50001}))
    s = c.api("settlements", **data)
    assert c.api("settlements", **data) == s
    c.api(
        "settlements/" + s["id"] + "/acknowledge",
        403,
        key=uid(),
        approve=True,
        evidence="self",
    )
    verify(c, s["id"])
    assert c.get(c.url)["balances"]["unsettled"] == 25000
