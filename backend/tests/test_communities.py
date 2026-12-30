from test_marketplace import content


def test_onboarding(market):
    m = market
    args = {"name_en": "Fiction", "name_ne": "नमुना", "district": "Demo"}
    m.local.api("admin/communities", 403, **args)
    m.admin.api("admin/communities", 201, **args)
    m.other.api(
        "communities/east/profile", 403, "PUT", version=0, content=content("Invalid")
    )
    m.local.api(
        "communities/east/profile",
        400,
        "PUT",
        version=0,
        content={**content("Invalid"), "phone": "private"},
    )
    m.setup()
    result = m.guest.get("public/communities")["communities"]
    assert len(result) == 1
    assert (
        len(m.guest.get("public/communities/" + result[0]["public_id"])["providers"])
        == 1
    )
