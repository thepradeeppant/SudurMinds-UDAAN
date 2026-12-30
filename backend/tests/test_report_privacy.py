from calendar import monthrange

from backend.app.availability import local_now
from backend.app.db import execute, get_db, one, uid
from backend.app.report_privacy import redacted
from test_earnings_demo import login, setup


def test_threshold(trip):
    c = setup(trip)
    assert redacted(c.get(c.url + "&category=product")) == {"suppressed": True}
    assert "providers" not in redacted(c.get(c.url))
    c.app.config["APP_ENV"] = "production"
    assert not c.get(c.url)["items"]
    assert not c.t.get("payments")["items"]
    c.app.config["APP_ENV"] = "testing"


def test_publication(trip):
    c = setup(trip)
    c.app.config["IMPACT_PUBLICATION_ENABLED"] = True
    today = local_now().date()
    path = "coordinator/impact/publication"
    period = {
        "from": str(today.replace(day=1)),
        "to": str(today.replace(day=monthrange(today.year, today.month)[1])),
    }
    key = c.api(path, action="propose", community=c.community, **period)["id"]
    confirm = {"action": "approve", "id": key, "community": c.community}
    c.api(path, 403, **confirm)
    with get_db():
        execute(
            """INSERT INTO memberships(public_id,user_id,community_id,role,status)
          SELECT ?,u.id,c.id,'coordinator','active' FROM users u,communities c
          WHERE c.public_id=? AND u.email='coordinator-b@example.invalid'""",
            uid(),
            c.community,
        )
    other = login(c.app, "coordinator-b")
    other.api(path, **confirm)
    public = one(
        """SELECT p.public_id FROM publication_permissions p JOIN communities c ON c.id=p.community_id
          WHERE c.public_id=? AND p.kind='community'""",
        c.community,
    )["public_id"]
    url = "public/communities/" + public + "/impact"
    assert c.t.get(url) == {
        **period,
        "revenue": 2085000,
        "contributors": 7,
        "origin": "fictional",
    }
    c.api(path, action="withdraw", community=c.community, id=key)
    assert c.t.get(url) == {}
