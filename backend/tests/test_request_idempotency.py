from backend.app.db import rows, uid
from test_bookings import payload


def test_retry(order):
    data = payload(order.c, order.draft)
    before = rows("SELECT * FROM inventory")
    receipts = [order.c.api("requests", 201, **data) for _ in range(3)]
    assert receipts[0] == receipts[1] == receipts[2]
    order.c.api("requests", 409, **(data | {"ack": False}))
    order.draft["items"][0]["quantity"] = -1
    order.c.api("requests", 400, **(data | {"key": uid()}))
    for table, count in [
        ("booking_requests", 1),
        ("request_events", 1),
        ("notifications", 2),
    ]:
        assert len(rows(f"SELECT * FROM {table}")) == count
    assert before == rows("SELECT * FROM inventory")
