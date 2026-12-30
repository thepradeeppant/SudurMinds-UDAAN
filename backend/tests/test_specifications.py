from backend.app.db import one
from test_bookings import login


def test_definition(allocation):
    a = allocation
    key = one("SELECT public_id FROM communities ORDER BY id")["public_id"]
    path = "communities/" + key + "/specifications"
    data = a.c.get(path)
    assert len(data["items"]) == 3
    login(a.o.app, "coordinator-b").get(path, 403)
    a.c.api(path, 400, name="Missing pickup", category="product", unit="piece")
    spec = a.c.api(path, name="Nature walk", category="guide", unit="group")
    a.c.api("specifications/" + spec["id"] + "/review", 403, version=1, approve=True)
