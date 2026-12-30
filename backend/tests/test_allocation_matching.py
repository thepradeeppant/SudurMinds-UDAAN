from backend.app.allocation_eligibility import ineligible
from backend.app.db import uid
from test_allocation import catalogue


def test_custom_match_required(order):
    catalogue(order.app)
    key = order.issue()
    order.c.api("quotes/" + key + "/accept", version=3, ack=True, key=uid())
    path = order.inbox + "/allocation"
    c = order.admin
    state = c.get(path)
    spec = next(s for s in state["specifications"] if s["category"] == "meal")
    c.api(
        path + "/match",
        409,
        key=uid(),
        version=0,
        part_version=4,
        position=1,
        specification=spec["id"],
        checked=True,
    )
    c.api(path + "/preview", key=uid(), version=0, part_version=4)
    assert c.get(path)["state"] == "unresolved"


def test_named_offer(allocation):
    from backend.app import publication as pub
    from backend.app.db import one
    from backend.app.marketplace import details

    a = allocation
    x = a.data["items"][1] | {"listing": "selected-elsewhere"}
    link = one("""SELECT l.*,p.provider_id,p.public_id listing FROM listing_specifications l JOIN publication_permissions p
          ON p.id=l.listing_id JOIN providers y ON y.id=p.provider_id WHERE y.display_name='Artisan A'""")
    rec = pub.gate(link["listing"])
    assert ineligible(rec, details(rec), link, x, a.data["terms"], set()) == "named"
