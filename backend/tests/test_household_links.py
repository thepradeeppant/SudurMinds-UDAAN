from backend.app.db import one


def test_shared(market):
    m = market
    a = m.path.split("/")[1]
    b = m.local.api(
        "providers",
        201,
        community="east",
        display_name="Second",
        consent_reference="demo",
    )["public_id"]
    m.admin.api("providers/" + b + "/verify")
    for p in (a, b):
        m.admin.api(
            "providers/" + p + "/delegations",
            201,
            membership="east",
            days=90,
            permission="household",
            consent_reference="demo",
            current_password=m.admin.password,
        )
    key = m.local.api(
        "households", 201, provider=a, reference_label="House", consent_reference="demo"
    )["public_id"]
    path = "households/" + key + "/links"
    m.other.api(path, 403, provider=b, reference="demo")
    m.local.api(path, provider=b, reference="demo")
    m.local.api(path, 409, provider=b, reference="demo")
    assert one("SELECT count(distinct household_id) n FROM providers")["n"] == 1
