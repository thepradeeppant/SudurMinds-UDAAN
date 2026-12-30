from backend.app.db import execute, get_db, rows, uid


def test_cancel_cleanup(order):
    stock = rows("SELECT * FROM inventory")
    key = order.issue()
    order.c.api("quotes/" + key + "/accept", key=uid(), ack=True, version=3)
    assert order.c.get(order.url)["parts"][0]["status"] == "awaiting_allocation"
    order.admin.api(order.inbox + "/review", 409, key=uid(), version=4)
    order.c.api(order.url + "/cancel", key=uid(), version=4)
    assert order.c.get(order.url)["total"] == 0
    assert stock == rows("SELECT * FROM inventory")
    assert not rows("SELECT * FROM reservations") and not rows("SELECT * FROM allocation_assignments")
    assert not rows(
        "SELECT 1 FROM sqlite_schema WHERE name IN ('sales','revenue','payments','assignments')"
    )
    with get_db():
        execute("UPDATE booking_requests SET closed_at=1")
    assert order.app.test_cli_runner().invoke(args=["cleanup-expired"]).exit_code == 0
    assert not rows("SELECT * FROM request_events") and not rows(
        "SELECT * FROM request_operations"
    )


def test_decline(order):
    order.send()
    with get_db():
        execute("UPDATE request_parts SET response_due=1")
    assert order.admin.get(order.inbox)["overdue"]
    order.admin.api(order.inbox + "/clarify", version=1, key=uid(), reason="What time?")
    order.admin.api(order.inbox + "/review", version=2, key=uid())
    order.admin.api(
        order.inbox + "/decline", version=3, key=uid(), reason="Unavailable"
    )
    assert order.c.get(order.url)["closed_at"]
