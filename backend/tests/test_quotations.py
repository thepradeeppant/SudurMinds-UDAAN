from backend.app.db import execute, get_db, one, uid


def test_expiry(order):
    key = order.issue()
    current = order.admin.get(order.inbox)["quotes"][0]
    assert current["expires_at"] - current["created_at"] == 86400
    with get_db():
        execute("UPDATE request_quotes SET created_at=1,expires_at=2")
    order.c.api("quotes/" + key + "/accept", 409, key=uid(), version=3, ack=True)
    assert order.admin.get(order.inbox)["status"] == "expired"
    order.c.api(order.local + "/requote", version=4, key=uid())
    order.admin.api(
        order.inbox + "/quotes", key=uid(), **(order.offer | {"version": 5})
    )


def test_revision(order):
    key = order.issue()
    order.lines[1]["price"] = 55000
    url = "coordinator/quotes/" + key + "/revise"
    data = order.offer | {"version": 3}
    order.lines[1]["quantity"] = 15
    order.admin.api(url, 400, key=uid(), **data)
    order.lines[1].update(
        quantity=20, substitution="provider", description="Alternative"
    )
    order.admin.api(url, 400, key=uid(), **data)
    order.lines[1].update(substitution="", description="")
    new = order.admin.api(url, key=uid(), **data)["quote"]
    assert order.c.get(order.url)["total"] == 2000000
    order.c.api("quotes/" + key + "/accept", 409, key=uid(), version=4, ack=True)
    order.c.api("quotes/" + new + "/accept", 400, key=uid(), version=4)
    order.c.api(
        "quotes/" + new + "/request-revision",
        key=uid(),
        version=4,
        reason="Lower price",
    )


def test_partial(order):
    order.draft.update(partial=True, alternatives=["similar"])
    key = order.issue()
    order.lines[1].update(quantity=15, substitution="similar", description="Cotton bag")
    order.admin.api(
        "coordinator/quotes/" + key + "/revise",
        key=uid(),
        **(order.offer | {"version": 3}),
    )
    assert order.admin.get(order.inbox)["quotes"][0]["total"] == 1650000


def test_withdrawn_pickup_and_rejection(order):
    key = order.issue()
    point = order.draft["pickup"]
    version = one("SELECT version FROM meeting_points WHERE public_id=?", point)[
        "version"
    ]
    order.admin.api(
        "meeting-points/" + point + "/withdraw", version=version, note="Desk closed"
    )
    order.c.api("quotes/" + key + "/accept", 409, key=uid(), version=3, ack=True)
    assert order.admin.get(order.inbox)["status"] == "quoted"
    order.c.api("quotes/" + key + "/reject", key=uid(), version=3)
    assert order.admin.get(order.inbox)["status"] == "awaiting_quote"
