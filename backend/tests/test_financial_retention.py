from backend.app.db import execute, get_db, one
from test_earnings_demo import setup


def test_retention(trip):
    c = setup(trip)
    with get_db():
        execute("UPDATE earning_items SET at=1")
        execute("UPDATE financial_verifications SET at=1")
    runner = c.app.test_cli_runner()
    r = runner.invoke(args=["cleanup-expired"])
    if r.exception:
        raise r.exception
    assert one("SELECT 1 FROM earning_items WHERE part='DEMO-DUE'")
    assert not one("SELECT 1 FROM earning_items WHERE part='DEMO-WALK'")
    assert one("SELECT 1 FROM earning_items WHERE part='DEMO-CRAFT'")
