from backend.app.db import execute, get_db, one, rows, uid
from test_payments import fulfilled, reconcile
from test_workflows import administrator, group, individual


def test_group_withdrawal_through_settlement(allocation):
    a = allocation
    f = group(a)
    for item in f.w["items"]:
        f.respond(item)
    x = next(i for i in f.w["items"] if i["name"] == "Artisan C")
    f.post(f.c, "fulfilment/" + x["id"] + "/withdraw", reason="Unavailable")
    f.post(f.c, f.wp + "/verify", 409, checked=True)
    a.refresh()
    a.action("recalculate")
    assert a.data["plan"]["items"][1]["missing"] == 5
    assert len(a.data["held"]) == 5
    a.pause("Artisan D", "resume")
    a.action("recalculate")
    a.action("approve")
    f.refresh()
    assert any(x["name"] == "Artisan D" for x in f.w["items"])
    reconcile(fulfilled(a, f))
    assert (
        one("SELECT sum(quantity) n FROM earning_items WHERE category='product'")["n"]
        == 20
    )
    assert one("SELECT count(DISTINCT provider) n FROM earning_items")["n"] == 6


def test_individual_complete(trip, monkeypatch):
    c, data = trip
    keys = (
        "origin",
        "destination",
        "departure",
        "transport",
        "scope",
        "limit",
        "selected",
    )
    route = c.api("discovery/search", **{k: data["preferences"][k] for k in keys})
    assert route["selected"] == data["preferences"]["selected"]
    f = individual(trip)
    admin = administrator(c.app)
    f.confirm()
    for i in sorted(f.w["items"], key=lambda i: i["start_at"]):
        stamp = i["start_at"]
        monkeypatch.setattr("backend.app.security.time.time", lambda stamp=stamp: stamp)
        with get_db():
            execute("UPDATE sessions SET last_seen=?,expires_at=?", stamp, stamp + 8000)
        f.refresh()
        url = "fulfilment/" + i["id"]
        f.post(
            f.c if i["assisted"] else f.provider,
            url + "/deliver",
            quantity=i["quantity"],
            reference="fictional",
        )
        if i["category"] == "product":
            code = f.post(c, "pickup/" + f.part + "/issue")["code"]
            f.post(
                f.c,
                "pickup/" + f.part + "/verify",
                code=code,
                lines={i["id"]: i["quantity"]},
            )
        else:
            f.post(c, url + "/receive")
    assert f.w["state"] == "completed"
    member = one(
        "SELECT public_id FROM memberships WHERE user_id=(SELECT id FROM users WHERE email='coordinator-a@example.invalid')"
    )["public_id"]
    path = (
        "coordinator/earnings?community="
        + f.c.get("account")["memberships"][0]["community"]
    )
    granted = set()
    for i in f.c.get(path)["items"]:
        if not i["direct"] and i["provider_key"] not in granted:
            admin.api(
                "financial-delegations",
                provider=i["provider_key"],
                member=member,
                reference="example",
            )
            granted.add(i["provider_key"])
        issuer = f.provider if i["direct"] else f.c
        version = f.c.get(path)["items"][0]["version"]
        entry = issuer.api(
            "payments",
            key=uid(),
            part=f.part,
            earning=i["id"],
            version=version,
            channel="cash",
            reference=uid(),
            amount=i["completed"],
        )
        c.api(
            "payments/" + entry["id"] + "/verify",
            key=uid(),
            approve=True,
            evidence="fictional",
        )
    assert f.c.get(path)["balances"]["received"] == 325000
    c.api(
        "feedback",
        key=uid(),
        part=f.part,
        position=f.r["eligible"][0],
        score=5,
        publish=False,
        comment="Practice",
    )
    assert len(rows("SELECT * FROM financial_entries")) == 7
