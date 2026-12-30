from backend.app.db import rows, uid


def test_partial_hold_and_cancel(allocation):
    a = allocation
    a.pause("Artisan C")
    a.action("approve", 409)
    a.action("recalculate")
    assert a.data["state"] == "shortage" and a.data["plan"]["items"][1]["missing"] == 5
    a.action("approve", 409)
    a.action("approve", partial=True)
    assert a.data["state"] == "partially_held" and len(a.data["held"]) == 5
    a.o.c.api(a.o.url + "/cancel", version=4, key=uid())
    assert all(x["state"] == "released" for x in rows("SELECT * FROM reservations"))
    assert not rows("SELECT * FROM rotation_events")


def test_requote(allocation):
    a = allocation
    a.action("approve")
    a.c.api(a.base + "/requote", key=uid(), **a.version, note="Need revised terms")
    a.c.get(a.path, 409)
    assert a.c.get(a.o.inbox)["status"] == "awaiting_quote"
    assert not rows("SELECT * FROM request_item_matches")
    q = a.c.api(a.o.inbox + "/quotes", key=uid(), **(a.o.offer | {"version": 5}))[
        "quote"
    ]
    a.c.get(a.path, 409)
    a.o.c.api("quotes/" + q + "/accept", version=6, ack=True, key=uid())
    a.refresh()
    assert not a.data["held"] and all(not x["specification"] for x in a.data["items"])
