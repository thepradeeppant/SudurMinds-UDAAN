from backend.app.db import execute, get_db, one, rows, uid
from backend.app.security import now
from test_accounts import Client
from test_allocation import catalogue
from test_bookings import demo, login, payload
from test_itineraries import saved


def stage(app):
    assert app.testing
    app.config["APP_ENV"] = "demo"
    try:
        runner = app.test_cli_runner()
        result = runner.invoke(args=["seed-workflow-demo"])
        if result.exit_code:
            raise result.exception
        assert runner.invoke(args=["seed-workflow-demo"]).exit_code != 0
    finally:
        app.config["APP_ENV"] = "testing"


def individual(trip):
    c, p = trip
    path, _ = saved(c, p)
    demo(c.app)
    catalogue(c.app)
    stage(c.app)
    d = {"kind": "saved", "itinerary": path.split("/")[1], "version": 1}
    ref = c.api("requests", 201, **payload(c, d))
    admin = login(c.app)
    part = c.get("requests/" + ref["request_id"])["parts"][0]["id"]
    url = "coordinator/requests/" + part
    admin.api(url + "/review", key=uid(), version=1)
    admin.api(url + "/review", key=uid(), version=2, progress="allocation")
    key = admin.api(url + "/allocation/preview", version=0, part_version=3, key=uid())[
        "id"
    ]
    data = admin.get(url + "/allocation")
    assert data["state"] == "proposed", [
        (x["position"], x["missing"], x["excluded"]) for x in data["plan"]["items"]
    ]
    admin.api("allocations/" + key + "/approve", version=1, part_version=3, key=uid())
    return Flow(c, admin, part)


class Flow:
    def __init__(self, c, admin, part):
        self.t = c
        self.c = admin
        self.part = part
        self.wp = "workflows/" + part
        self.tp = "trips/" + part
        self.provider = login(c.app, "provider-a")
        self.refresh()

    def refresh(self):
        self.w = self.c.get(self.wp)
        self.r = self.t.get(self.tp)
        assert self.r["state"] == self.w["state"]
        self.v = self.w["version"]

    def post(self, client, path, status=200, **body):
        result = client.api(path, status, **({"version": self.v, "key": uid()} | body))
        self.refresh()
        return result

    def respond(self, i, accept=True):
        if i["assisted"]:
            return self.post(
                self.c,
                "coordinator/tasks/" + i["id"] + "/assisted-response",
                accept=accept,
                channel="person",
                responded=now(),
                reference="demo",
                reason="unavailable",
            )
        return self.post(
            self.provider,
            "provider/tasks/" + i["id"] + "/respond",
            accept=accept,
            reason="other",
        )

    def accept(self):
        for i in self.w["items"]:
            if i["state"] == "offered":
                self.respond(i)
        assert self.w["state"] == "verification"

    def confirm(self):
        self.accept()
        self.post(self.c, self.wp + "/verify", checked=True)
        assert self.r["state"] == "consent" and self.r["rules"]
        self.ack = {
            "verification": self.r["verification"],
            "rules": True,
            "agree": True,
            "key": uid(),
            "version": self.v,
        }
        self.post(self.t, self.tp + "/consent", **self.ack)
        self.t.api(self.tp + "/consent", **self.ack)
        assert self.r["state"] == "confirmed"
        assert len(rows("SELECT * FROM booking_consents")) == 1


def group(a):
    a.action("approve")
    return Flow(a.o.c, a.c, a.o.p["id"])


def administrator(app):
    user = Client(app, "reviewer").register()
    with get_db():
        execute("UPDATE users SET is_admin=1 WHERE public_id=?", user.public)
    return user


def test_group(allocation):
    a = allocation
    f = group(a)
    for i in f.w["items"]:
        f.respond(i, i["name"] != "Artisan C")
    assert f.r["state"] == "reallocate"
    assert "Artisan" not in str(f.r)
    f.post(f.c, f.wp + "/verify", 409, checked=True)
    a.refresh()
    a.action("recalculate")
    assert a.data["plan"]["items"][1]["missing"] == 5
    a.pause("Artisan D", "resume")
    a.action("recalculate")
    a.action("approve")
    f.refresh()
    f.confirm()
    assert f.r["total"] == 1900000
    assert len(rows("SELECT * FROM rotation_events")) == 6
    assert (
        len(
            [
                n
                for n in f.c.get("notifications")["notifications"]
                if n["event"] == "confirmed"
            ]
        )
        == 1
    )


def test_individual(trip, monkeypatch):
    f = individual(trip)
    assert f.provider.get("provider/tasks")["items"]
    f.confirm()
    x = f.w["items"][0]
    f.t.api("feedback", 409, key=uid(), part=f.part, position=x["position"], score=5)
    f.t.api(
        "fulfilment/" + x["id"] + "/deliver", 403, version=f.v, key=uid(), quantity=1
    )
    for i in sorted(f.w["items"], key=lambda i: i["start_at"]):
        stamp = i["start_at"]
        monkeypatch.setattr("backend.app.security.time.time", lambda stamp=stamp: stamp)
        with get_db():
            execute("UPDATE sessions SET last_seen=?,expires_at=?", stamp, stamp + 4000)
        f.refresh()
        path = "fulfilment/" + i["id"]
        f.post(
            f.c if i["assisted"] else f.provider,
            path + "/deliver",
            quantity=i["quantity"],
            reference="fictional",
        )
        if i["category"] == "product":
            token = f.post(f.t, "pickup/" + f.part + "/issue")
            f.post(
                f.c,
                "pickup/" + f.part + "/verify",
                code=token["code"],
                lines={i["id"]: i["quantity"]},
            )
        else:
            f.post(f.t, path + "/receive")
    assert f.w["state"] == "completed"
    assert f.t.get("trips")["items"][0]["state"] == "completed"
    assert f.c.get("coordinator/operations")["items"][0]["state"] == "completed"
    assert all(
        x["task"]["state"] == "completed"
        for x in f.provider.get("provider/tasks")["items"]
    )
    admin = administrator(f.c.app)
    path = (
        "public/communities/"
        + f.t.get("requests/" + one("SELECT id FROM booking_requests")["id"])["parts"][
            0
        ]["community_key"]
        + "/feedback"
    )
    for pos in f.r["eligible"][:3]:
        result = f.t.api(
            "feedback",
            key=uid(),
            part=f.part,
            position=pos,
            score=4,
            publish=True,
            comment="Great",
        )
        assert f.t.get(path)["average"] is None
        admin.api(
            "moderation/feedback/" + result["id"] + "/review",
            version=1,
            decision="approved",
            reason="Checked",
        )
    assert f.t.get(path)["average"] == 4
    f.t.api(
        "feedback/" + result["id"], 200, "PATCH", version=2, key=uid(), withdraw=True
    )
    assert f.t.get(path)["average"] is None
