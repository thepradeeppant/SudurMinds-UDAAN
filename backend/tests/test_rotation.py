from backend.app.db import execute, get_db, one, rows


def test_ties_and_turns(allocation):
    a = allocation
    with get_db():
        execute("UPDATE rotation_entries SET position=1")
    a.action("recalculate")
    first = a.data["plan"]["lines"]
    a.action("recalculate")
    assert first == a.data["plan"]["lines"]
    assert not rows("SELECT * FROM rotation_events")
    a.action("approve")
    a.answer("Kitchen A", True)
    a.answer("Artisan C", False)
    assert len(rows("SELECT * FROM rotation_events")) == 1
    assert (
        one("SELECT count(*) n FROM rotation_entries WHERE last_turn IS NOT NULL")["n"]
        == 1
    )
    a.action("release", note="Test again")
    a.action("recalculate")
    assert a.data["plan"]["lines"][0]["name"] == "Kitchen B"


def test_policy(allocation):
    a = allocation
    key = one("SELECT public_id FROM communities ORDER BY id")["public_id"]
    path = "communities/" + key + "/allocation-policy"
    result = a.c.api(path, hold_hours=12, extension_hours=6, order=[])
    a.c.api("allocation-policies/" + result["id"] + "/review", 403, approve=True)
    assert a.c.get(path)["policy"]["hold_hours"] == 24
    from test_accounts import Client

    reviewer = Client(a.o.app, "rotation-review").register()
    with get_db():
        execute("UPDATE users SET is_admin=1 WHERE public_id=?", reviewer.public)
    reviewer.api("allocation-policies/" + result["id"] + "/review", approve=True)
    assert a.c.get(path)["policy"]["hold_hours"] == 12
    a.action("approve", 409)
    a.action("recalculate")
    a.action("approve")
    assert all(
        x["expires_at"] - x["created_at"] <= 43200
        for x in rows("SELECT * FROM reservations")
    )
