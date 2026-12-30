from backend.app.db import one, uid
from test_allocation import catalogue
from test_bookings import demo, login
from test_workflows import administrator, stage


def seed(app):
    demo(app)
    catalogue(app)
    stage(app)
    a = administrator(app)
    cli = app.test_cli_runner()
    assert cli.invoke(args=["seed-earnings-demo"]).exit_code != 0
    app.config["APP_ENV"] = "demo"
    try:
        r = cli.invoke(args=["seed-earnings-demo"])
        if r.exception:
            raise r.exception
        assert cli.invoke(args=["seed-earnings-demo"]).exit_code != 0
    finally:
        app.config["APP_ENV"] = "testing"
    return a


def setup(trip):
    app = trip[0].app
    reviewer = seed(app)
    c = login(app)
    c.community = c.get("account")["memberships"][0]["community"]
    c.url = "coordinator/earnings?community=" + c.community
    c.reviewer = reviewer
    c.provider = login(app, "provider-a")
    c.t = login(app, "traveller-a")
    return c


def draft(c):
    x = next(
        i for i in c.provider.get("earnings/me")["items"] if i["part"] == "DEMO-CRAFT"
    )
    return {
        "key": uid(),
        "part": x["part"],
        "earning": x["id"],
        "version": x["version"],
        "amount": 40000,
        "channel": "cash",
        "reference": uid(),
    }


def test_demo(trip):
    c = setup(trip)
    data = c.get(c.url)
    assert data["origin"] == "fictional"
    assert data["balances"]["unsettled"] == 50000
    assert data["balances"]["outstanding"] == 135000
    assert data["metrics"]["households"] == 1
    assert data["metrics"]["mixed"] == 1
    assert data["metrics"]["net"] == 2085000
    assert data["metrics"]["gross"] == 2125000
    assert data["metrics"]["received"] == 2035000
    assert data["metrics"]["completed"] == 2225000
    assert data["metrics"]["refunded"] == 5000
    assert data["metrics"]["reversed"] == 35000
    assert data["metrics"]["nonstay"] == 6
    assert data["metrics"]["earning"] == 7
    assert data["average"] == 417000
    reports = c.get("pilot-imports")["batches"]
    assert [(r["rows"], r["invalid"], r["duplicates"]) for r in reports] == [
        (1, 0, 0),
        (2, 1, 1),
    ]
    assert "sample1" not in str(reports)
    assert not one("SELECT 1 FROM booking_requests")
