from backend.app.db import execute, get_db, one


def test_no_private_point_or_raw_position(corridor):
    c, p, ids = corridor
    with get_db():
        execute(
            "UPDATE meeting_points SET consent_reference='sensitive',source_reference='restricted'"
        )
        execute(
            "INSERT INTO households(public_id,community_id,reference_label,consent_reference) VALUES('fixture',1,'Secret house','secret')"
        )
        execute("UPDATE providers SET household_id=1 WHERE community_id=1")
    before = one("SELECT count(*) n FROM audit_events")
    c.api("discovery/search", 400, latitude=12, longitude=15, **p)
    result = c.api("discovery/search", **p)
    for forbidden in (
        "sensitive",
        "restricted",
        "Secret house",
        "household",
        "consent_reference",
        "verified_by",
        "created_by",
        "editor",
        "source_reference",
        "Expired",
        "Closed",
    ):
        assert forbidden not in str(result)
    assert result["matches"][0]["point"]["public_id"] == ids[0]
    assert one("SELECT count(*) n FROM audit_events") == before
