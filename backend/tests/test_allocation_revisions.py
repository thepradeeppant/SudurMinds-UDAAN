from backend.app.db import rows, uid
from test_bookings import payload


def test_stale_and_replay(allocation):
    a = allocation
    old = a.version
    a.action("recalculate")
    a.c.api(a.base + "/approve", 409, key=uid(), **old)
    before = a.version | {"key": uid()}
    for _ in range(2):
        a.c.api(a.base + "/approve", **before)
    assert len(rows("SELECT * FROM reservations")) == 6
    a.o.draft["guests"] = 22
    a.o.c.api(a.o.url + "/amend", version=4, **payload(a.o.c, a.o.draft))
    assert not rows("SELECT * FROM reservations WHERE state='held'")
