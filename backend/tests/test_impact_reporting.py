from datetime import datetime

from backend.app.availability import KTM
from backend.app.db import execute, get_db
from test_earnings_demo import setup


def test_nepal_boundaries(trip):
    c = setup(trip)
    with get_db():
        execute(
            "UPDATE financial_verifications SET at=?",
            int(datetime(2025, 2, 1, tzinfo=KTM).timestamp()),
        )
    r = c.get(c.url + "&from=2025-02-01&to=2025-02-28")
    assert r["metrics"]["net"] == 2085000
    assert sum(x["net"] for x in r["details"]) == r["metrics"]["net"]
    assert r["previous"] is None
    assert c.get(c.url + "&from=2025-01-01&to=2025-01-31")["metrics"].get("net", 0) == 0
    c.get(c.url + "&from=2025-03-01&to=2025-01-01", 400)
