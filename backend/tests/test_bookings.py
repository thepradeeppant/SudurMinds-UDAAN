from backend.app.db import execute, get_db, rows, uid
from backend.app.validation import hash_password
from test_accounts import Client
from test_itineraries import saved


def login(app, name="coordinator-a"):
    client = Client(app, name)
    with get_db():
        execute(
            "UPDATE users SET password_hash=? WHERE email=?",
            hash_password(client.password),
            client.login,
        )
    client.sign_in()
    return client


def demo(app):
    app.config["APP_ENV"] = "demo"
    try:
        result = app.test_cli_runner().invoke(args=["seed-booking-demo"])
        if result.exit_code:
            raise result.exception
    finally:
        app.config["APP_ENV"] = "testing"


class Order:
    def __init__(self, trip):
        self.c, self.plan = trip
        self.app = self.c.app
        demo(self.app)
        self.admin = login(self.app)
        self.c.register()
        self.draft = self.c.get("requests/options")["sample"]

    def send(self):
        data = payload(self.c, self.draft)
        result = self.c.api("requests", 201, **data)
        self.url = "requests/" + result["request_id"]
        self.p = self.c.get(self.url)["parts"][0]
        self.inbox = "coordinator/requests/" + self.p["id"]
        self.local = "request-parts/" + self.p["id"]
        return result

    def issue(self, **kwargs):
        self.send()
        self.admin.api(self.inbox + "/review", key=uid(), version=1)
        self.lines = [
            {"price": x["price"], "quantity": x["quantity"]} for x in self.p["items"]
        ]
        self.offer = {"version": 2, "reason": "Estimate", "items": self.lines} | kwargs
        return self.admin.api(self.inbox + "/quotes", key=uid(), **self.offer)["quote"]


def payload(c, draft):
    review = c.api("requests/preview", draft=draft)
    return {"draft": draft, "key": uid(), "ack": True, "review": review["review"]}


def test_saved(trip):
    c, p = trip
    path, _ = saved(c, p)
    d = {"kind": "saved", "itinerary": path.split("/")[1], "version": 1}
    draft = payload(c, d)
    ref = c.api("requests", 201, **draft)
    a = login(c.app)
    for _ in range(2):
        result = c.get("requests/" + ref["request_id"])
        assert result["total"] == 325000 and result["excluded"][0]["cost"] == 100000
        assert (
            a.get("coordinator/requests")["parts"][0]["reference"]
            == result["reference"]
            == ref["reference"]
        )
    url = "coordinator/requests/" + result["parts"][0]["id"]
    assert "wildlife" not in str(a.get(url)).lower()
    a.api(url + "/review", key=uid(), version=1)
    with get_db():
        execute(
            "UPDATE inventory SET quantity=0 WHERE listing_id IN (SELECT listing_id FROM listing_planning_details WHERE fixture='souvenir')"
        )
    a.api(url + "/review", 409, version=2, key=uid(), progress="allocation")
    with get_db():
        execute(
            "UPDATE inventory SET quantity=30 WHERE listing_id IN (SELECT listing_id FROM listing_planning_details WHERE fixture='souvenir')"
        )
    assert (
        a.api(url + "/review", version=2, key=uid(), progress="allocation")["status"]
        == "awaiting_allocation"
    )
    with get_db():
        execute("UPDATE inventory SET quantity=0")
    c.api("requests/preview", 409, draft=d)
    assert len(rows("SELECT * FROM booking_requests")) == 1


def test_recheck_named_offer_on_accept(trip):
    c, p = trip
    path, _ = saved(c, p)
    d = {"kind": "saved", "itinerary": path.split("/")[1], "version": 1}
    request = c.api("requests", 201, **payload(c, d))
    a = login(c.app)
    part = c.get("requests/" + request["request_id"])["parts"][0]
    url = "coordinator/requests/" + part["id"]
    a.api(url + "/review", version=1, key=uid())
    lines = [{"price": x["price"], "quantity": x["quantity"]} for x in part["items"]]
    quote = a.api(
        url + "/quotes", reason="Published terms", items=lines, key=uid(), version=2
    )
    assert "request_id" not in quote
    with get_db():
        execute("UPDATE listings SET price=price+1 WHERE category='meal'")
    c.api("quotes/" + quote["quote"] + "/accept", 409, key=uid(), ack=True, version=3)
    assert a.get(url)["status"] == "quoted"


def test_multistop(trip):
    c, p = trip
    points = rows("SELECT public_id FROM meeting_points WHERE is_primary=1 ORDER BY id")
    prefs = p["preferences"]
    prefs.update(
        selected=[r["public_id"] for r in points[:2]],
        limit=180,
        days=1,
        accommodation="none",
    )
    products = rows("""SELECT public_id FROM publication_permissions x JOIN listings l ON x.id=l.id
    WHERE l.category='product' ORDER BY l.id LIMIT 2""")
    p["items"] = [
        {
            "id": x["public_id"],
            "day": 1,
            "start": 600 + i * 100,
            "quantity": 1,
            "locked": False,
        }
        for i, x in enumerate(products)
    ]
    path, _ = saved(c, p)
    d = {"kind": "saved", "itinerary": path.split("/")[1], "version": 1}
    data = payload(c, d)
    with get_db():
        execute(
            "UPDATE memberships SET status='revoked' WHERE community_id=2 AND role='coordinator'"
        )
    c.api("requests", 409, **data)
    assert not rows("SELECT * FROM booking_requests")
    with get_db():
        execute(
            "UPDATE memberships SET status='active' WHERE community_id=2 AND role='coordinator'"
        )
    ref = c.api("requests", 201, **data)
    a = login(c.app)
    b = login(c.app, "coordinator-b")
    left, right = [client.get("coordinator/requests")["parts"][0] for client in (a, b)]
    assert (
        left["reference"] == right["reference"] == ref["reference"]
        and left["id"] != right["id"]
    )
    a.get("coordinator/requests/" + right["id"], 403)
    assert "Orchard Hill" not in str(a.get("coordinator/requests/" + left["id"]))
    c.api("request-parts/" + left["id"] + "/cancel", version=1, key=uid())
    current = c.get("requests/" + ref["request_id"])
    assert not current["closed_at"] and current["total"] == right["total"]
