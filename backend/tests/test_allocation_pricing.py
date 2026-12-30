from itertools import product

from backend.app.allocation import distribute
from backend.app.pricing import cost


def candidate(cap, idx, minimum=1, step=1, split=True):
    return {
        "provider": idx,
        "listing": idx,
        "increment": step,
        "minimum": minimum,
        "available": cap,
        "split": split,
        "exclusive": False,
        "occupancy": 1,
        "price": 50000,
        "unit": "piece",
    }


def test_minimum_and_invariants():
    lines, gap, _ = distribute(20, [candidate(17, 1, 5), candidate(10, 2, 5)])
    assert not gap and [x["quantity"] for x in lines] == [15, 5]
    for demand, c1, c2 in product(range(1, 21), range(1, 11), range(1, 11)):
        lines, remaining, unknown = distribute(
            demand, [candidate(c1, 1), candidate(c2, 2)]
        )
        assert not unknown and remaining == max(0, demand - c1 - c2)
        assert sum(x["quantity"] for x in lines) == demand - remaining
        assert all(0 < x["quantity"] <= x["available"] for x in lines)


def test_indivisible_and_grams():
    bulk = candidate(750000, 1)
    lines, gap, unknown = distribute(1000000, [bulk])
    assert gap == 250000 and not unknown
    rooms = [candidate(2, i, split=False) | {"occupancy": 2} for i in (1, 2)]
    assert distribute(4, rooms)[1] == 4
    lines, gap, _ = distribute(4, [r | {"split": True} for r in rooms])
    assert not gap and [r["units"] for r in lines] == [4, 4]
    lines, missing, _ = distribute(
        20, [candidate(12, 1, split=False), candidate(8, 2, split=False)]
    )
    assert not lines and missing == 20
    lines, missing, _ = distribute(
        1250, [candidate(800, 1, 250, 250), candidate(500, 2, 250, 250)]
    )
    assert not missing and [x["quantity"] for x in lines] == [750, 500]
    assert (
        sum(cost({"price": 20000, "unit": "kg"}, x["quantity"]) for x in lines) == 25000
    )
