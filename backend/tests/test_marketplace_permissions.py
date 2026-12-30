from backend.app.db import one
from test_marketplace import offer


def test_revocation_and_scope(market):
    m = market
    r = m.create()
    path = "listings/" + r["public_id"]
    m.guest.get(path, 401)
    m.other.get(path, 403)
    m.other.api(path, 403, "PATCH", offer=offer(), version=r["version"])
    m.other.api(m.path + "/listings", 403, **offer())
    assert m.local.get(path) == r
    grants = m.admin.get(m.path + "/delegations")["delegations"]
    for d in grants:
        if d["permission"] != "profile":
            m.admin.api("delegations/" + d["public_id"], 200, "DELETE")
    m.local.get(path, 403)
    m.local.api(path, 403, "PATCH", offer=offer(), version=r["version"])
    assert one("SELECT COUNT(*) n FROM listing_revisions")["n"] == 1
    assert m.local.get(m.path)["display_name"] == "Private artisan"


def test_self_service(market):
    m = market
    p = m.person.api(
        "providers/apply", 201, community="east", display_name="Test", consent=True
    )
    path = "providers/" + p["public_id"]
    m.local.api(path + "/verify")
    r = m.person.api(path + "/listings", 201, **offer())
    m.local.get("listings/" + r["public_id"], 403)
    assert m.person.get(path + "/listings")["rights"]["inventory"]
    m.local.api(
        "listings/" + r["public_id"], 403, "PATCH", version=r["version"], offer=offer()
    )
    m.local.api(
        "publication-permissions/" + r["public_id"] + "/withdraw",
        403,
        version=r["version"],
    )
    assert m.person.get("listings/" + r["public_id"]) == r
