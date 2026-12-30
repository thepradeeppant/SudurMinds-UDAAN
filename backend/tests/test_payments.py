from backend.app.db import execute, get_db, one, rows, uid
from backend.app.security import now
from test_workflows import administrator, group


def fulfilled(a,flow=None):
    f = flow or group(a)
    f.confirm()
    f.reviewer = administrator(f.c.app)
    f.cid = one(
        "SELECT public_id FROM communities WHERE id=(SELECT community_id FROM request_parts WHERE id=?)",
        f.part,
    )["public_id"]
    f.url = "coordinator/earnings?community=" + f.cid
    with get_db():
        execute("UPDATE reservations SET start_at=?,end_at=?", now() - 30, now() + 600)
    products = {}
    for x in f.w["items"]:
        if x["state"]!="accepted":
            continue
        f.post(
            f.c,
            "fulfilment/" + x["id"] + "/deliver",
            quantity=x["quantity"],
            reference="delivery",
        )
        if x["category"] == "product":
            products[x["id"]] = x["quantity"]
        else:
            f.post(f.t, "fulfilment/" + x["id"] + "/receive")
    code = f.post(f.t, "pickup/" + f.part + "/issue")["code"]
    f.post(f.c, "pickup/" + f.part + "/verify", code=code, lines=products)
    assert f.w["state"] == "completed"
    return f


def verify(f, key):
    f.reviewer.api(
        "payments/" + key + "/verify", key=uid(), approve=True, evidence="demo"
    )


def pay(f, amount=1900000):
    data = {
        "part": f.part,
        "version": f.c.get(f.url)["items"][0]["version"],
        "key": uid(),
        "channel": "cash",
        "amount": amount,
        "reference": uid(),
    }
    key = f.c.api("payments", **data)["id"]
    verify(f, key)
    assert f.c.api("payments", **data)["id"] == key
    return key


def test_real_workflow_fixture(allocation):
    reconcile(fulfilled(allocation))


def reconcile(f):
    before = f.c.get(f.url)
    assert before["metrics"]["completed"] == 1900000 and before["balances"]["net"] == 0
    assert before["estimates"] == {"quoted": 0, "confirmed": 0}
    key = pay(f)
    assert len(rows("SELECT * FROM financial_entries")) == 1
    report = f.c.get(f.url)
    assert report["categories"] == {"meal": 700000, "guide": 200000, "product": 1000000}
    assert report["balances"]["unsettled"] == 1900000
    assert report["metrics"]["participating"] == 6
    for x in report["items"]:
        m = one(
            "SELECT public_id FROM memberships WHERE user_id=(SELECT id FROM users WHERE email='coordinator-a@example.invalid')"
        )["public_id"]
        f.reviewer.api(
            "financial-delegations",
            provider=x["provider_key"],
            member=m,
            reference="fiction",
        )
        version = f.c.get(f.url)["items"][0]["version"]
        s = f.c.api(
            "settlements",
            key=uid(),
            version=version,
            part=f.part,
            earning=x["id"],
            amount=x["net"],
            channel="cash",
            reference=uid(),
        )
        verify(f, s["id"])
    after = f.c.get(f.url)
    assert after["metrics"]["earning"] == 6 and after["balances"]["unsettled"] == 0
    assert after["metrics"]["received"] == after["metrics"]["net"] == 1900000
    assert sum(i["net"] for i in after["details"]) == 1900000
    assert f.t.get(f.tp + "/payments")["confirmed"] == 1900000
    f.t.get(f.url, 403)
    refund = f.c.api(
        "payments/" + key + "/refunds",
        key=uid(),
        reference=uid(),
        amount=100000,
        reason="demo",
    )
    verify(f, refund["id"])
    assert f.c.get(f.url)["balances"]["unsettled"] == -100000


def test_cancelled_projection(allocation):
    f = group(allocation)
    url = (
        "coordinator/earnings?community="
        + f.c.get("account")["memberships"][0]["community"]
    )
    assert f.c.get(url)["estimates"] == {"quoted": 1900000, "confirmed": 0}
    f.confirm()
    assert f.c.get(url)["estimates"] == {"quoted": 1900000, "confirmed": 1900000}
    f.post(f.t, f.tp + "/cancel", reason="Change of plans")
    r = f.c.get(url)
    assert r["estimates"] == {"quoted": 0, "confirmed": 0}
    assert not r["items"] and r["balances"]["net"] == 0


def test_partial_group_payment(allocation):
    f = fulfilled(allocation)
    pay(f, 950000)
    r = f.c.get(f.url)
    assert r["balances"]["net"] == r["balances"]["outstanding"] == 950000
    assert r["balances"]["received"] == 0
    assert all(x["net"] * 2 == x["completed"] for x in r["items"])
