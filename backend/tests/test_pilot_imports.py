from backend.app.availability import DAY, local_now
from backend.app.db import one
from backend.app.imports import COLUMNS


def batch(m):
    row = f"ext1,नमुना,Fiction,ne,workshop,person,12.50,no,5,1,30,1,0,,,,,{local_now().date()},granted\n"
    return {
        "source": "demo",
        "origin": "fictional",
        "provider": m.path.split("/")[1],
        "csv": ",".join(COLUMNS) + "\n" + row,
    }


def test_rehearsal(market, app):
    m = market
    data = batch(m)
    url = "pilot-imports/preview"
    m.local.api(url, 403, **(data | {"origin": "pilot"}))
    m.other.api(url, 403, **data)
    today = local_now().date()
    checks = [
        ("12.50", "-1", "npr"),
        (str(today), str(today - 90 * DAY), "stale"),
        ("Fiction", "sample@example.invalid", "private"),
        (
            "workshop,person,12.50,no,5,1,30,1,0,,,,,",
            "product,piece,12.50,no,5,1,0,1,0,,,Unknown square,Collect here,",
            "pickup",
        ),
    ]
    for old, new, code in checks:
        report = m.local.api(url, **(data | {"csv": data["csv"].replace(old, new)}))
        assert code in [issue[1] for issue in report["issues"]]
        assert new not in str(report["issues"])
    assert not one("SELECT 1 FROM listings")
    assert m.local.api(
        url, **(data | {"csv": data["csv"].replace("granted", "pending")})
    )["invalid"]
    assert (
        m.local.api(url, **(data | {"csv": data["csv"] + data["csv"].splitlines()[1]}))[
            "duplicates"
        ]
        == 1
    )
    b = m.local.api(url, **data)
    assert b["invalid"] == 0 and "ext1" not in str(b)
    assert not one("SELECT 1 FROM listings")
    path = "pilot-imports/" + b["id"]
    m.local.api(path + "/confirm", 409, **data)
    m.local.api(path + "/review", decision="attested", evidence="demo check")
    m.local.api(path + "/review", 403, decision="approved", evidence="self")
    m.admin.api(path + "/review", decision="approved", evidence="review")
    m.local.api(
        path + "/confirm",
        409,
        **(data | {"csv": data["csv"].replace("12.50", "13.50")}),
    )
    assert m.local.api(path + "/confirm", **data)["drafts"] == 1
    m.local.api(path + "/confirm", 409, **data)
    assert m.guest.get("public/listings")["total"] == 0
    for mode in ("staging", "production", "development"):
        app.config["APP_ENV"] = mode
        m.local.api(url, 403, **data)
    app.config["APP_ENV"] = "testing"
