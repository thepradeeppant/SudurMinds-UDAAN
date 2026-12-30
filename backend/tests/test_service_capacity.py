from backend.app.reservations import load


def test_overnight_and_non_overlapping(allocation):
    row = {
        "resource_id": 1,
        "start_at": 22 * 3600,
        "end_at": 30 * 3600,
        "units": 2,
        "exclusive": False,
    }
    other = row | {"start_at": 30 * 3600, "end_at": 32 * 3600, "units": 3}
    assert load(1, 24 * 3600, 31 * 3600, [row, other]) == 3
    assert load(1, 24 * 3600, 30 * 3600, [row]) == 2
    assert load(1, 30 * 3600, 32 * 3600, [row]) == 0
    assert load(1, 24 * 3600, 26 * 3600, [row | {"exclusive": True}]) > 1000
