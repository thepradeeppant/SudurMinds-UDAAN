from backend.app.payment_distribution import distribute


def test_paisa():
    weights = {
        "a": 420000,
        "b": 280000,
        "c": 400000,
        "d": 350000,
        "e": 250000,
        "f": 200000,
    }
    for n in range(1, 1900001, 273):
        d = distribute(n, weights)
        assert sum(d.values()) == n and all(v <= weights[k] for k, v in d.items())
    assert distribute(950000, weights) == {k: v // 2 for k, v in weights.items()}
    assert distribute(1, {"b": 1, "a": 1}) == {"a": 1}
