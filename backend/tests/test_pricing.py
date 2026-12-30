from backend.app.pricing import budget, cost, units


def test_units():
    for kind, expected in {
        "person": 5,
        "group": 1,
        "meal": 5,
        "session": 1,
        "hour": 2,
        "day": 1,
        "half_day": 1,
        "room_night": 3,
        "person_night": 5,
        "kg": 1000,
        "100g": 100,
        "piece": 1,
        "set": 1,
        "pack": 1,
    }.items():
        offer = {"unit": kind, "duration": 65, "occupancy": 2, "price": 30000}
        assert units(offer, 5) == expected
    assert cost({"unit": "kg", "price": 101}, 500) == 51
    assert cost({"unit": "piece", "price": 0}, 12) == 0
    assert (
        budget({"budget_basis": "person", "budget_paisa": 500000, "travellers": 4})
        == 2000000
    )
