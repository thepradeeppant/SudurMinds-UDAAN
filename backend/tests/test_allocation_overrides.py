from backend.app.db import execute, get_db, uid
from test_accounts import Client


def test_authorized_exception(allocation):
    a = allocation
    line = a.data["plan"]["items"][1]["choices"][1]
    edit = {
        "reason": "emergency",
        "position": 1,
        "quantity": 7,
        "listing": line["listing"],
    }
    a.action("override", 400, **edit)
    a.action("override", **edit, note="Emergency change")
    pending = a.data["overrides"][0]
    a.action("approve", 409)
    url = "allocation-overrides/" + pending["id"] + "/review"
    a.c.api(url, 403, key=uid(), approve=True)
    reviewer = Client(a.o.app, "independent").register()
    with get_db():
        execute("UPDATE users SET is_admin=1 WHERE public_id=?", reviewer.public)
    from backend.app.db import one

    cid = one("SELECT public_id FROM communities ORDER BY id")["public_id"]
    ex = reviewer.get("communities/" + cid + "/allocation-policy")["exceptions"]
    assert ex[0]["provider"] == "Artisan B" and ex[0]["quantity"] == 7
    reviewer.api(url, key=uid(), approve=True)
    a.refresh()
    assert len(a.data["proposals"]) == 2
    assert (
        next(x for x in a.data["plan"]["lines"] if x["position"] == 1)["name"]
        == "Artisan B"
    )
    assert a.data["events"][0]["event"] == "override_approved"


def test_routine_and_limits(allocation):
    a = allocation
    line = a.data["plan"]["items"][1]["choices"][1]
    data = {
        "reason": "pickup",
        "position": 1,
        "listing": line["listing"],
        "note": "Pickup timing",
    }
    a.action("override", 409, quantity=70, **data)
    a.action("override", quantity=7, **data)
    assert any(x["reason"] == "override" for x in a.data["plan"]["lines"])


def test_own_share_needs_independent_action(allocation):
    from backend.app.db import one

    a = allocation
    line = a.data["plan"]["items"][1]["choices"][0]
    original = one("SELECT id FROM users WHERE email='coordinator-a@example.invalid'")[
        "id"
    ]
    # Exercise the conflict gate independently of provider registration rules.
    from unittest.mock import patch

    from backend.app import allocation_workflow as flow

    real = flow.candidates

    def conflict(*args):
        options, rejected = real(*args)
        for x in options:
            if x["listing"] == line["listing"]:
                x["owner"] = original
        return options, rejected

    with patch.object(flow, "candidates", side_effect=conflict):
        a.action("recalculate")
        a.action("approve", 403)
        a.action(
            "override",
            listing=line["listing"],
            quantity=8,
            position=1,
            reason="pickup",
            note="Pickup",
        )
        assert a.data["overrides"] and not a.data["overrides"][0]["independent"]
