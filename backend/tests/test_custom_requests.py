from backend.app.db import uid


def test_group(order):
    ref = order.send()
    for _ in range(2):
        assert (
            order.c.get(order.url)["reference"]
            == ref["reference"]
            == order.admin.get(order.inbox)["reference"]
        )
    assert order.p["status"] == "submitted"
    order.draft["items"][0]["title"] = "Other meal"
    assert order.c.api("requests/preview", draft=order.draft)["total"] is None
    for change in [
        {"guests": 51},
        {"guests": True},
        {"pickup": "invalid"},
        {"end": 400},
        {"phone": "9866666666"},
        {"price": 1},
    ]:
        order.c.api(
            "requests/preview",
            409 if "pickup" in change else 400,
            draft=order.draft | change,
        )
    order.admin.api(order.inbox + "/review", key=uid(), version=1)
    order.admin.api(
        order.inbox + "/review", 409, key=uid(), version=2, progress="allocation"
    )
