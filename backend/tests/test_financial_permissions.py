from backend.app.db import execute, get_db, uid
from test_earnings_demo import draft, login, setup


def test_access(trip):
    c = setup(trip)
    other = login(c.app, "coordinator-b")
    for client in [other, c.provider, c.t, c.reviewer]:
        client.get(c.url, 403)
        client.api("payments", 403, part="DEMO-20", key=uid())
    assert "household" not in str(c.t.get("payments"))
    assert "Artisan" not in str(c.provider.get("earnings/me"))
    c.t.api("payments", 403, **draft(c))
    x = next(
        i for i in c.reviewer.get("financial-delegations")["options"] if i["grant_id"]
    )
    c.reviewer.api(
        "financial-delegations",
        provider=x["provider"],
        member=x["member"],
        revoke=x["grant_id"],
    )
    assert not any(
        i["provider_key"] == x["provider"] for i in c.get("earnings/me")["items"]
    )
    with get_db():
        execute(
            """INSERT INTO memberships(public_id,user_id,community_id,role,status)
          SELECT ?,u.id,c.id,'coordinator','active' FROM users u,communities c
          WHERE c.public_id=? AND u.email='coordinator-b@example.invalid'""",
            uid(),
            c.community,
        )
    share = next(i for i in other.get(c.url)["items"] if i["part"] == "DEMO-DUE")
    assert not share["collect"]
    other.api("payments", 403, part="DEMO-DUE", key=uid())
    other.api("settlements", 403, part="DEMO-DUE", earning=share["id"], key=uid())
