from backend.app.db import uid
from test_bookings import payload


def test_amend(order):
    key = order.issue()
    order.draft["items"][1]["quantity"] = 15
    order.c.api(order.url + "/amend", **payload(order.c, order.draft), version=3)
    order.c.api("quotes/" + key + "/accept", 409, key=uid(), version=4, ack=True)
    p = order.admin.get(order.inbox)
    assert p["total"] == 1650000 and p["revisions"][0]["items"][1]["quantity"] == 20
    assert p["quotes"][0]["result"] == "superseded"


def test_phone_withdrawal(order):
    order.draft.update(share_phone=True, phone="9866666666")
    order.send()
    order.draft.update(share_phone=False, phone="")
    order.c.api(order.url + "/amend", version=1, **payload(order.c, order.draft))
    assert "9866666666" not in str(order.admin.get(order.inbox))
    assert "9866666666" not in str(order.admin.get(order.local + "/history"))


def test_budget_only_amendment_retry(order):
    key = order.issue()
    order.draft["budget"] += 50000
    change = payload(order.c, order.draft)
    path = order.url + "/amend"
    receipt = order.c.api(path, version=3, **change)
    assert order.c.api(path, version=3, **change) == receipt
    assert order.c.get(order.url)["budget"] == 2050000
    part = order.admin.get(order.inbox)
    assert part["revision"] == 2 and part["quotes"][0]["result"] == "superseded"
    assert "budget" not in str(part) and "request_id" not in part
    order.c.api("quotes/" + key + "/accept", 409, version=4, ack=True, key=uid())
    assert sum(e["event"] == "amended" for e in part["events"]) == 1
