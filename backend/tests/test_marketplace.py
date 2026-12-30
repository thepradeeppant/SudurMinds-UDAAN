import secrets
from datetime import timedelta

from backend.app.availability import local_now
from backend.app.db import execute, get_db, one
from backend.app.migrations import upgrade
from backend.app.security import digest, now
from backend.app.validation import hash_password
from test_accounts import Client


def content(title):
    return {
        "title": title,
        "language": "en",
        "description": "Fictional example",
        "wheelchair": "yes",
        "languages": "Nepali",
    }


def offer(product=False):
    data = {
        "category": "workshop",
        "price": 12345,
        "unit": "person",
        "capacity": 8,
        "duration": 45,
        "free": False,
        "content": content("Bamboo class"),
    }
    if product:
        data.update(
            category="product",
            unit="piece",
            point="Community desk",
            instructions="Collect in person",
            content=content("Bamboo basket"),
        )
    return data


def slot(resource="Studio"):
    date = (local_now().date() + timedelta(days=2)).isoformat()
    return {
        "resource": resource,
        "first_day": date,
        "last_day": date,
        "weekday": None,
        "capacity": 6,
        "start_min": 600,
        "end_min": 660,
    }


class Market:
    def __init__(self, app):
        upgrade()
        self.db = get_db()
        self.admin, self.local, self.other, self.person, self.guest = [
            Client(app, n) for n in ("admin", "local", "other", "person", "guest")
        ]
        with self.db:
            for c in (self.admin, self.local, self.other, self.person):
                raw = secrets.token_hex(24)
                user = execute(
                    "INSERT INTO users(public_id,display_name,email,password_hash,is_admin) VALUES(?,?,?,?,?)",
                    c.name,
                    c.name,
                    c.login,
                    hash_password(c.password) if c == self.admin else "disabled",
                    c == self.admin,
                ).lastrowid
                execute(
                    "INSERT INTO sessions(public_id,user_id,token_hash,created_at,last_seen,expires_at) VALUES(?,?,?,?,?,?)",
                    c.name,
                    user,
                    digest(raw),
                    now(),
                    now(),
                    now() + 3600,
                )
                c.c.set_cookie("sy_session", raw)
            for name, user in (("east", 2), ("west", 3)):
                cid = execute(
                    "INSERT INTO communities(public_id,name_en,name_ne,district) VALUES(?,?,?,?)",
                    name,
                    name,
                    name,
                    "Demo",
                ).lastrowid
                execute(
                    "INSERT INTO memberships(public_id,user_id,community_id,role,status) VALUES(?,?,?,'coordinator','active')",
                    name,
                    user,
                    cid,
                )
        pid = self.local.api(
            "providers",
            201,
            community="east",
            display_name="Private artisan",
            consent_reference="private-ref",
        )["public_id"]
        self.path = "providers/" + pid
        self.admin.api(self.path + "/verify")
        for permission in ["profile", "listing", "inventory"]:
            self.admin.api(
                self.path + "/delegations",
                201,
                membership="east",
                days=90,
                permission=permission,
                consent_reference="private-ref",
                current_password=self.admin.password,
            )

    def publish(self, r):
        public = r["public_id"]
        pending = self.local.api(
            f"publication-permissions/{public}/submit",
            version=r["version"],
            authority={k: "private-ref" for k in r["required"]},
            days=90,
            confirmed=True,
        )
        return self.admin.api(
            f"reviews/{public}/decision",
            version=pending["version"],
            decision="published",
            checked=True,
        )

    def setup(self):
        for path, title in [
            ("communities/east/profile", "Demo valley"),
            (self.path + "/public-profile", "Demo maker"),
        ]:
            self.publish(
                self.local.api(path, 200, "PUT", content=content(title), version=0)
            )

    def create(self, product=False):
        r = self.local.api(self.path + "/listings", 201, **offer(product))
        path = "listings/" + r["public_id"]
        if product:
            r = self.local.api(
                path + "/inventory", 200, "PUT", version=r["version"], quantity=5
            )
        return self.local.api(
            path + "/availability",
            200,
            "PUT",
            version=r["version"],
            slots=[slot("Desk" if product else "Studio")],
        )


def test_artisan_search(market):
    m = market
    m.setup()
    a = m.create()
    b = m.create(True)
    assert not one("SELECT 1 FROM households")
    assert m.guest.get("public/listings")["total"] == 0
    for x in [a, b]:
        m.publish(x)
    result = m.guest.get(
        "public/listings?q=bamboo&language=nepali&access=wheelchair&available=yes&date="
        + slot()["first_day"]
    )
    assert {x["category"] for x in result["listings"]} == {"product", "workshop"}
    assert m.guest.get("public/listings?category=product&max=12344")["total"] == 0
    assert (
        m.guest.get("public/listings?category=workshop&group=7&available=yes")["total"]
        == 0
    )
    for x in result["listings"]:
        detail = m.guest.get("public/listings/" + x["public_id"])
        for forbidden in (
            "Private artisan",
            "private-ref",
            "@example.invalid",
            "household",
            "provider_id",
            "authority",
            "contact",
            "resource",
        ):
            assert forbidden not in str(detail)
        assert detail["provider"]["title"] == "Demo maker"
    assert (
        one(
            "SELECT count(*) n FROM audit_events WHERE provider_id=1 AND authority IS NOT NULL"
        )["n"]
        >= 6
    )
