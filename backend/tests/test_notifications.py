from backend.app.db import uid


def test_notifications(order):
    order.send()
    key = uid()
    for _ in range(2):
        order.c.api(order.local + "/comments", key=key, body="Please review")
    assert len(order.admin.get(order.local + "/comments")["comments"]) == 1
    notes = order.admin.get("notifications")
    assert notes["unread"] == 2 and "Please review" not in str(notes)
    url = "notifications/" + notes["notifications"][0]["id"] + "/read"
    order.c.api(url, 404)
    order.admin.api(url)
    assert order.admin.get("notifications")["unread"] == 1
    order.admin.api("notifications/read-all")
    assert order.admin.get("notifications")["unread"] == 0
