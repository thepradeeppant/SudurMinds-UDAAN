from backend.app.db import execute, get_db, rows


def test_pause(allocation):
    a = allocation
    a.pause("Artisan A")
    a.action("recalculate")
    assert a.data["plan"]["items"][1]["missing"] == 8
    with get_db():
        execute(
            "UPDATE participation_pauses SET start_day='2000-01-01',end_day='2000-01-02'"
        )
    a.action("recalculate")
    assert not a.data["plan"]["missing"]
    assert not rows("SELECT * FROM rotation_events")
