from backend.app.db import execute, get_db, uid
from test_bookings import login


def test_boundaries(order):
    order.draft.update(share_phone=True, phone="9866666666")
    order.send()
    assert order.admin.get(order.inbox)["terms"]["phone"] == "9866666666"
    assert "budget" not in str(order.admin.get(order.inbox))
    for other in [login(order.app, "coordinator-b"), login(order.app, "provider-a")]:
        other.get(order.url, 404)
        other.get(order.inbox, 403)
        other.api(order.inbox + "/review", 403, key=uid(), version=1)
        other.get(order.local + "/history", 403)
        other.get(order.local + "/comments", 403)
    order.admin.get(order.url, 404)
    order.c.get(order.inbox, 403)
    key = uid()
    order.admin.api(order.inbox + "/review", key=key, version=1)
    with get_db():
        execute("UPDATE memberships SET status='revoked' WHERE role='coordinator'")
    order.admin.api(order.inbox + "/review", 403, key=key, version=1)
    order.admin.get(order.inbox, 403)
    assert not order.admin.get("notifications")["notifications"]
