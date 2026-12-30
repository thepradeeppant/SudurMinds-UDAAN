from backend.app.db import one
from backend.app.meeting_points import arrivals


def test_point_workflow(market):
    m = market
    base = "communities/east/meeting-points"
    data = {
        "name_en": "Practice hall",
        "name_ne": "नमुना",
        "latitude": 28.72,
        "longitude": 80.13,
        "accuracy_metres": 25,
        "point_type": "hall",
        "access_notes": "Gate",
        "car_access": True,
        "taxi_access": False,
        "is_primary": True,
        "source_reference": "fixture",
        "consent_reference": "fixture",
        "days": 30,
    }
    m.other.get(base, 403)
    m.guest.get(base, 401)
    m.person.api(base, 403, **data)
    for bad in (
        {"latitude": 91},
        {"longitude": 1.123456},
        {"days": 91},
        {"consent_reference": ""},
    ):
        m.local.api(base, 400, **{**data, **bad})
    key = m.local.api(base, 201, **data)["public_id"]
    assert m.local.get(base)["points"][0]["can_submit"] == 1
    assert not m.admin.get(base)["points"][0]["can_submit"]
    path = "meeting-points/" + key
    m.other.api(path, 403, "PATCH", version=1, **data)
    m.local.api(path + "/submit", version=1)
    m.local.api(path + "/review", 403, version=2, decision="verified", checked=True)
    m.admin.api(path + "/review", version=2, decision="changes", note="Clarify")
    m.local.api(path, 200, "PATCH", version=3, **data)
    m.local.api(path + "/submit", version=4)
    m.admin.api(path + "/review", version=5, decision="verified", checked=True)
    assert arrivals(1, "car")[0]["public_id"] == key and not arrivals(1, "taxi")
    m.local.api(path + "/withdraw", 409, version=5, note="stale")
    m.local.api(path + "/withdraw", version=6, note="removed")
    assert not arrivals(1, "car")
    assert one("SELECT count(*) n FROM meeting_point_reviews")["n"] == 3
