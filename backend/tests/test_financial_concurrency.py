import sqlite3
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from backend.app.db import one, uid
from test_earnings_demo import draft, login, setup


def test_race_and_rollback(trip):
    c = setup(trip)
    data = draft(c)
    with patch("backend.app.finance.record", side_effect=sqlite3.IntegrityError):
        c.provider.api("payments", 409, **data)
    assert not one("SELECT 1 FROM financial_entries WHERE part='DEMO-CRAFT'")
    second = login(c.app, "provider-a")
    gate = Barrier(2)

    def submit(a):
        csrf = a.c.get("/api/auth/csrf").json["csrf"]
        gate.wait(timeout=15)
        return a.c.post(
            "/api/payments",
            headers={"X-CSRF-Token": csrf},
            json=data | {"key": uid(), "reference": uid()},
        ).status_code

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(submit, [c.provider, second])) == [200, 409]
    assert (
        one("SELECT count(*) n FROM financial_entries WHERE part='DEMO-CRAFT'")["n"]
        == 1
    )
