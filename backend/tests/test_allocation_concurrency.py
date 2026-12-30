import sqlite3
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

import pytest
from backend.app import reservations
from backend.app.db import one, rows, uid
from test_allocation import Allocation
from test_bookings import Order, login


def second(first):
    o = object.__new__(Order)
    o.__dict__.update(first.o.__dict__)
    q = o.issue()
    o.c.api("quotes/" + q + "/accept", key=uid(), version=3, ack=True)
    a = object.__new__(Allocation)
    a.o = o
    a.c = login(o.app)
    a.path = o.inbox + "/allocation"
    a.refresh()
    for item in a.data["items"]:
        spec = next(
            s for s in a.data["specifications"] if s["category"] == item["category"]
        )
        a.post(
            a.path + "/match",
            position=item["position"],
            specification=spec["id"],
            checked=True,
        )
    a.action("recalculate")
    return a


@pytest.mark.parametrize("kind", ["product", "guide", "meal"])
def test_race(order, kind):
    order.draft["items"] = [x for x in order.draft["items"] if x["category"] == kind]
    a = Allocation(order)
    b = second(a)
    gate = Barrier(2)

    def run(x):
        client = x.c.c
        token = client.get("/api/auth/csrf").json["csrf"]
        gate.wait(timeout=10)
        return client.post(
            "/api/" + x.base + "/approve",
            headers={"X-CSRF-Token": token},
            json=x.version | {"key": uid()},
        ).status_code

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(run, [a, b])) == [200, 409]
    assert one("SELECT count(DISTINCT allocation_id) n FROM reservations")["n"] == 1
    assert one("SELECT sum(units) n FROM reservations")["n"] == 20


def test_forced_failure(allocation):
    a = allocation
    hold = reservations.hold

    def crash(*args):
        hold(*args)
        if len(rows("SELECT * FROM reservations")) == 3:
            raise sqlite3.IntegrityError("injected failure")

    with patch.object(reservations, "hold", side_effect=crash):
        a.action("approve", 409)
    assert not rows("SELECT * FROM reservations") and a.data["state"] == "proposed"
    a.action("approve")
