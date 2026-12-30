from backend.app.db import execute, get_db, one, rows, uid
from backend.app.reservations import respond
from flask import g


def catalogue(app):
    assert app.testing
    app.config["APP_ENV"] = "demo"
    try:
        result = app.test_cli_runner().invoke(args=["seed-allocation-demo"])
        if result.exit_code:
            raise result.exception
    finally:
        app.config["APP_ENV"] = "testing"


class Allocation:
    def __init__(self, o):
        self.o = o
        catalogue(o.app)
        q = o.issue()
        o.c.api("quotes/" + q + "/accept", key=uid(), version=3, ack=True)
        self.c = o.admin
        self.path = o.inbox + "/allocation"
        self.refresh()
        for x in self.data["items"]:
            spec = next(
                s for s in self.data["specifications"] if s["category"] == x["category"]
            )
            self.post(
                self.path + "/match",
                position=x["position"],
                specification=spec["id"],
                checked=True,
            )
        self.action("recalculate")

    def refresh(self):
        self.data = self.c.get(self.path)
        self.base = "allocations/" + str(self.data["id"])
        self.version = {k: self.data[k] for k in ("version", "part_version")}

    def post(self, url, status=200, **data):
        r = self.c.api(url, status, **({"key": uid()} | self.version | data))
        self.refresh()
        return r

    def action(self, action, status=200, **data):
        return self.post(self.base + "/" + action, status, **data)

    def provider(self, name):
        return (
            "providers/"
            + one("SELECT public_id FROM providers WHERE display_name=?", name)[
                "public_id"
            ]
            + "/participation"
        )

    def pause(self, name, action="pause"):
        path = self.provider(name)
        self.c.api(path + "/" + action, version=self.c.get(path)["version"])
        self.refresh()

    def answer(self, name, accept):
        r = next(x for x in self.data["held"] if x["name"] == name)
        g.user = one("SELECT * FROM users WHERE email='coordinator-a@example.invalid'")
        with get_db():
            execute("BEGIN IMMEDIATE")
            respond(r["id"], accept)
        self.refresh()


def test_split(allocation):
    a = allocation
    plan = a.data["plan"]
    assert plan["subtotal"] == 1900000 and not plan["missing"]
    assert {x["name"]: (x["quantity"], x["subtotal"]) for x in plan["lines"]} == {
        "Kitchen A": (12, 420000),
        "Kitchen B": (8, 280000),
        "Local Guide": (1, 200000),
        "Artisan A": (8, 400000),
        "Artisan B": (7, 350000),
        "Artisan C": (5, 250000),
    }
    assert not rows("SELECT * FROM reservations")
    a.action("approve")
    assert len(a.data["held"]) == 6 and a.data["state"] == "held"
    part = a.o.c.get(a.o.url)["parts"][0]
    assert part["hold_until"] and not part["partial_hold"]
    assert "Artisan A" not in str(part)
    assert plan["subtotal"] // a.data["terms"]["guests"] == 95000
    assert not rows("SELECT * FROM rotation_events")


def test_replacement(allocation):
    a = allocation
    a.action("approve")
    a.answer("Artisan A", True)
    a.answer("Artisan B", True)
    a.answer("Artisan C", False)
    a.action("recalculate")
    assert a.data["plan"]["items"][1]["missing"] == 5
    a.action("approve", 409)
    a.pause("Artisan D", "resume")
    a.action("recalculate")
    assert [x["name"] for x in a.data["plan"]["lines"]] == ["Artisan D"]
    a.action("approve")
    assert len(a.data["held"]) == 6 and len(rows("SELECT * FROM rotation_events")) == 2
