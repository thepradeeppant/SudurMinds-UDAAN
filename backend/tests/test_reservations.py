from backend.app.db import execute, get_db, one, rows, uid
from backend.app.reservations import stock


def test_expiry(allocation):
    a = allocation
    a.action("approve")
    r = next(x for x in a.data["held"] if x["name"] == "Artisan A")
    path = "reservations/" + r["id"] + "/extend"
    a.post(path, note="Awaiting provider")
    a.post(path, 409, note="Too late")
    with get_db():
        execute("UPDATE reservations SET expires_at=1")
    a.refresh()
    assert not a.data["held"] and a.data["state"] == "expired"
    assert not rows("SELECT * FROM rotation_events")


def test_stock(allocation):
    a = allocation
    a.action("approve")
    product = next(x for x in a.data["held"] if x["name"] == "Artisan A")
    path = "public/listings/" + product["listing"]
    assert a.c.get(path)["quantity"] == 0
    rec = one(
        "SELECT * FROM publication_permissions WHERE public_id=?", product["listing"]
    )
    assert stock(rec["id"]) == 8
    with get_db():
        execute(
            """INSERT INTO marketplace_delegations(public_id,community_id,provider_id,membership_id,permission,consent_reference,
           granted_at,expires_at,recorded_by) SELECT ?,community_id,provider_id,membership_id,'inventory','demo',granted_at,expires_at,recorded_by
           FROM allocation_delegations WHERE provider_id=?""",
            uid(),
            rec["provider_id"],
        )
    a.c.api(
        "listings/" + product["listing"] + "/inventory",
        409,
        "PUT",
        quantity=0,
        version=rec["version"],
    )
    a.post("reservations/" + product["id"] + "/release", note="Released")
    assert a.c.get(path)["quantity"] == 8


def test_pause_after_hold_preserves_others(allocation):
    a = allocation
    a.action("approve")
    kept = {x["id"] for x in a.data["held"] if x["name"] != "Artisan C"}
    a.pause("Artisan C")
    assert kept == {x["id"] for x in a.data["held"]}
    assert a.data["state"] == "reallocate"
    assert not rows("SELECT * FROM rotation_events")
    assert not rows(
        "SELECT 1 FROM sqlite_schema WHERE name IN ('sales','revenue','payments')"
    )
